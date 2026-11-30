"""Step 3: simple interpretable models + 90% intervals + plant-scale recipe search.

Inputs : cleaned_lab_runs.csv, tools/economics.py
Models : standardized ridge on the 5 knobs
           yield     alpha=2.0, raw space
           impurity  alpha=1.0, log1p space
           Pd        alpha=0.5, rows with non-null residual_Pd_ppm
"""
import itertools
import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tools.economics import batch_size_kgA, cost_per_kg, pmi  # noqa: E402

DATA = os.path.join(HERE, "cleaned_lab_runs.csv")
KNOBS = ["T", "eq_B", "solvent", "t_dose", "cat"]

HOLDOUTS = [
    ("H01", 80.0, 1.10, 3.5, 1.0, 1.5),
    ("H02", 85.0, 1.15, 3.0, 1.5, 1.2),
    ("H03", 75.0, 1.05, 4.0, 2.0, 1.0),
    ("H04", 88.0, 1.20, 3.0, 1.0, 1.8),
    ("H05", 82.0, 1.12, 3.5, 2.5, 0.8),
    ("H06", 78.0, 1.08, 5.0, 1.5, 1.0),
    ("H07", 85.0, 1.10, 2.5, 1.0, 1.5),
    ("H08", 90.0, 1.15, 3.0, 0.5, 1.5),
    ("H09", 80.0, 1.15, 3.5, 3.0, 0.7),
    ("H10", 84.0, 1.08, 3.2, 2.0, 1.1),
]

GRID = dict(
    T=[76, 78, 80, 82, 84, 86],
    eq_B=[1.02, 1.05, 1.08, 1.10],
    solvent=[3.0, 3.2, 3.5, 4.0],
    t_dose=[1.0, 1.5, 2.0, 2.5],
    cat=[0.75, 1.0, 1.25, 1.5],
)


def make_model(alpha):
    return make_pipeline(StandardScaler(), Ridge(alpha=alpha))


def loocv_rmse(model, X, y):
    pred = cross_val_predict(model, X, y, cv=LeaveOneOut())
    return float(np.sqrt(np.mean((np.asarray(y) - pred) ** 2)))


def fit_models(df):
    X = df[KNOBS].astype(float)

    # --- Yield ---
    y_y = df["yield_pct"].astype(float)
    m_y = make_model(2.0)
    rmse_y = loocv_rmse(m_y, X, y_y)
    half90_y = max(1.645 * rmse_y, 1.5)
    m_y.fit(X, y_y)

    # --- Impurity I (log1p space) ---
    y_i = np.log1p(np.clip(df["impurity_pct"].astype(float), 0.0, None))
    m_i = make_model(1.0)
    rmse_i_log = loocv_rmse(m_i, X, y_i)
    half90_i_log = max(1.645 * rmse_i_log, 0.12)
    m_i.fit(X, y_i)

    # --- Residual Pd (non-null rows only) ---
    pd_df = df[df["residual_Pd_ppm"].notna()]
    X_pd = pd_df[KNOBS].astype(float)
    y_pd = pd_df["residual_Pd_ppm"].astype(float)
    m_pd = make_model(0.5)
    rmse_pd = loocv_rmse(m_pd, X_pd, y_pd)
    m_pd.fit(X_pd, y_pd)

    return dict(
        m_y=m_y, m_i=m_i, m_pd=m_pd,
        rmse_y=rmse_y, half90_y=half90_y,
        rmse_i_log=rmse_i_log, half90_i_log=half90_i_log,
        rmse_pd=rmse_pd, n_pd=len(pd_df),
    )


def predict(models, X):
    """Return DataFrame with yld_pred/lo90, imp_pred/hi90, pd_pred for rows of X."""
    X = X[KNOBS].astype(float)
    yld = models["m_y"].predict(X)
    pred_log = models["m_i"].predict(X)
    out = pd.DataFrame(index=X.index)
    out["yld_pred"] = yld
    out["yld_lo90"] = yld - models["half90_y"]
    out["imp_pred"] = np.expm1(pred_log)
    out["imp_hi90"] = np.expm1(pred_log + models["half90_i_log"])
    out["pd_pred"] = models["m_pd"].predict(X)
    return out


def add_economics(df):
    """cost_eur and pmi evaluated at max(yld_pred, 50)."""
    costs, pmis = [], []
    for _, r in df.iterrows():
        c = {k: float(r[k]) for k in KNOBS}
        y = max(float(r["yld_pred"]), 50.0)
        costs.append(cost_per_kg(c, y))
        pmis.append(pmi(c, y))
    df["cost_eur"] = costs
    df["pmi"] = pmis
    return df


def main():
    df = pd.read_csv(DATA)
    models = fit_models(df)

    print(f"Training rows: {len(df)}   (Pd model rows: {models['n_pd']})")
    print(f"Yield     LOOCV RMSE = {models['rmse_y']:.3f}   half90_y = {models['half90_y']:.3f}")
    print(f"Impurity  LOOCV RMSE (log1p) = {models['rmse_i_log']:.4f}   "
          f"half90_i_log = {models['half90_i_log']:.4f}")
    print(f"Pd        LOOCV RMSE = {models['rmse_pd']:.3f} ppm")


    hold = pd.DataFrame(HOLDOUTS, columns=["id"] + KNOBS)
    hold = pd.concat([hold, predict(models, hold)], axis=1)
    hold = add_economics(hold)
    cols = ["id"] + KNOBS + ["yld_pred", "yld_lo90", "imp_pred", "imp_hi90",
                             "pd_pred", "cost_eur", "pmi"]
    print("\n=== Holdout plant conditions H01-H10 (500 L, plant) ===")
    with pd.option_context("display.width", 220, "display.max_columns", None):
        print(hold[cols].round(
            {"yld_pred": 2, "yld_lo90": 2, "imp_pred": 3, "imp_hi90": 3,
             "pd_pred": 2, "cost_eur": 2, "pmi": 2}).to_string(index=False))


    keys = list(GRID)
    cand = pd.DataFrame(list(itertools.product(*[GRID[k] for k in keys])), columns=keys)
    cand["kgA"] = [batch_size_kgA("plant", s, e) for s, e in zip(cand["solvent"], cand["eq_B"])]
    cand = pd.concat([cand, predict(models, cand)], axis=1)
    cand = add_economics(cand)

    strict = cand[(cand["yld_lo90"] >= 90.0) & (cand["imp_hi90"] <= 0.15)
                  & (cand["pd_pred"] <= 9.5) & (cand["solvent"] >= 3.0)]
    if len(strict) > 0:
        picked, label = strict, "strict 90% filter"
    else:
        picked = cand[(cand["yld_pred"] >= 92.0) & (cand["imp_pred"] <= 0.15)
                      & (cand["pd_pred"] <= 9.5) & (cand["solvent"] >= 3.0)]
        label = "FALLBACK filter (no candidate passed yld_lo90>=90 & imp_hi90<=0.15)"

    print(f"\nCandidates evaluated: {len(cand)}   strict passes: {len(strict)}   "
          f"fallback passes: {len(picked) if len(strict) == 0 else 'n/a'}")
    print(f"=== Top 10 lowest-cost candidates ({label}) ===")
    top = picked.sort_values("cost_eur").head(10)
    show = KNOBS + ["kgA", "yld_pred", "yld_lo90", "imp_pred", "imp_hi90", "pd_pred", "cost_eur"]
    if top.empty:
        print("No candidates pass either filter.")
    else:
        with pd.option_context("display.width", 220, "display.max_columns", None):
            print(top[show].round(
                {"kgA": 1, "yld_pred": 2, "yld_lo90": 2, "imp_pred": 3,
                 "imp_hi90": 3, "pd_pred": 2, "cost_eur": 2}).to_string(index=False))


if __name__ == "__main__":
    main()
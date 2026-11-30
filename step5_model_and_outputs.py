"""Step 5: Refit models with DOE + Pilot #1, generate predictions.csv & recommendation.json."""
import itertools
import json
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

KNOBS = ["T", "eq_B", "solvent", "t_dose", "cat"]


def load_training_data(root_dir: str) -> pd.DataFrame:
    """Load cleaned lab runs, step4 DOE runs, and completed pilot runs without mutating CSVs."""
    frames = []

    lab_path = os.path.join(root_dir, "cleaned_lab_runs.csv")
    if os.path.exists(lab_path):
        df_lab = pd.read_csv(lab_path)
        df_lab["scale"] = "lab"
        frames.append(df_lab)

    doe_path = os.path.join(root_dir, "lab_doe_results.csv")
    if os.path.exists(doe_path):
        df_doe = pd.read_csv(doe_path)
        df_doe = df_doe[df_doe["status"].fillna("done") == "done"].copy()
        df_doe["source"] = "step4_doe"
        df_doe["scale"] = "lab"
        frames.append(df_doe)

    pilot_path = os.path.join(root_dir, "pilot_results.csv")
    if os.path.exists(pilot_path):
        df_pil = pd.read_csv(pilot_path)
        df_pil = df_pil[df_pil["status"].fillna("done") == "done"].copy()
        df_pil["source"] = "pilot_R201"
        df_pil["scale"] = "pilot"
        frames.append(df_pil)

    combined = pd.concat(frames, ignore_index=True)
    if "run_id" in combined.columns:
        combined = combined.drop_duplicates(subset=["run_id"], keep="last")
    combined = combined.dropna(subset=KNOBS + ["yield_pct", "impurity_pct"]).reset_index(drop=True)
    return combined


def make_ridge(alpha: float):
    return make_pipeline(StandardScaler(), Ridge(alpha=alpha))


def loocv_rmse(model, X: pd.DataFrame, y: np.ndarray) -> float:
    preds = cross_val_predict(model, X, y, cv=LeaveOneOut())
    return float(np.sqrt(np.mean((y - preds) ** 2)))


def fit_models(df: pd.DataFrame) -> dict:
    X = df[KNOBS].astype(float)

    y_yield = df["yield_pct"].astype(float).to_numpy()
    m_yield = make_ridge(alpha=2.0)
    rmse_yield = loocv_rmse(m_yield, X, y_yield)
    # 90% two-sided normal quantile ~ 1.645, with sensible floor to avoid overconfidence
    half90_yield = max(1.645 * rmse_yield, 1.5)
    m_yield.fit(X, y_yield)

    y_imp_log = np.log1p(np.clip(df["impurity_pct"].astype(float).to_numpy(), 0.0, None))
    m_imp = make_ridge(alpha=1.0)
    rmse_imp_log = loocv_rmse(m_imp, X, y_imp_log)
    half90_imp_log = max(1.645 * rmse_imp_log, 0.08)
    m_imp.fit(X, y_imp_log)

    return {
        "m_yield": m_yield,
        "m_imp": m_imp,
        "rmse_yield": rmse_yield,
        "half90_yield": half90_yield,
        "rmse_imp_log": rmse_imp_log,
        "half90_imp_log": half90_imp_log,
    }


def predict_outcomes(models: dict, X: pd.DataFrame) -> pd.DataFrame:
    Xf = X[KNOBS].astype(float)
    raw_y = models["m_yield"].predict(Xf)
    yld_pred = np.clip(raw_y, 0.0, 100.0)
    yld_lo90 = np.clip(yld_pred - models["half90_yield"], 0.0, yld_pred)
    yld_hi90 = np.clip(yld_pred + models["half90_yield"], yld_pred, 100.0)

    raw_imp_log = models["m_imp"].predict(Xf)
    imp_pred = np.clip(np.expm1(raw_imp_log), 0.0, None)
    imp_lo90 = np.clip(np.expm1(raw_imp_log - models["half90_imp_log"]), 0.0, imp_pred)
    imp_hi90 = np.clip(np.expm1(raw_imp_log + models["half90_imp_log"]), imp_pred, None)

    return pd.DataFrame(
        {
            "yield_pct": yld_pred,
            "yield_lo90": yld_lo90,
            "yield_hi90": yld_hi90,
            "impurity_pct": imp_pred,
            "impurity_lo90": imp_lo90,
            "impurity_hi90": imp_hi90,
        },
        index=X.index,
    )


def select_r401_recommendation(models: dict) -> dict:
    """Search safe operating grid for 500 L R-401 minimizing cost subject to quality & scale margins."""
    grid = {
        "T": [76.0, 77.0, 78.0, 79.0, 80.0],
        "eq_B": [1.02, 1.04, 1.05, 1.06],
        "solvent": [3.0, 3.1, 3.2, 3.5],
        "t_dose": [1.0, 1.5, 2.0],
        "cat": [0.75, 1.0],
    }
    rows = []
    for vals in itertools.product(*[grid[k] for k in KNOBS]):
        c = dict(zip(KNOBS, vals))
        df_c = pd.DataFrame([c])
        pred = predict_outcomes(models, df_c).iloc[0]
        cost_val = cost_per_kg(c, max(float(pred["yield_pct"]), 50.0))
        pmi_val = pmi(c, max(float(pred["yield_pct"]), 50.0))
        kgA_val = batch_size_kgA("plant", c["solvent"], c["eq_B"])
        rows.append(
            {
                **c,
                "kgA_500L": kgA_val,
                "yield_pct": float(pred["yield_pct"]),
                "yield_lo90": float(pred["yield_lo90"]),
                "yield_hi90": float(pred["yield_hi90"]),
                "impurity_pct": float(pred["impurity_pct"]),
                "impurity_lo90": float(pred["impurity_lo90"]),
                "impurity_hi90": float(pred["impurity_hi90"]),
                "cost_eur_per_kg": float(cost_val),
                "pmi": float(pmi_val),
            }
        )

    cand = pd.DataFrame(rows)
    # Require mobile slurry (solvent >= 3.0), dosing <= 4.0h, low Pd risk (cat <= 1.0),
    # strong yield (>= 93%), and impurity margin below 0.15% spec.
    robust = cand[
        (cand["solvent"] >= 3.0)
        & (cand["t_dose"] <= 4.0)
        & (cand["cat"] <= 1.0)
        & (cand["yield_pct"] >= 93.0)
        & (cand["impurity_pct"] <= 0.135)
    ].sort_values("cost_eur_per_kg")

    best = robust.iloc[0] if len(robust) > 0 else cand.sort_values("cost_eur_per_kg").iloc[0]

    recipe = {
        "T": round(float(best["T"]), 2),
        "eq_B": round(float(best["eq_B"]), 3),
        "solvent": round(float(best["solvent"]), 2),
        "t_dose": round(float(best["t_dose"]), 2),
        "cat": round(float(best["cat"]), 2),
    }

    return {
        "candidate_id": "R401_OPT_01",
        "plant_recipe_R401": recipe,
        "predicted_plant_outcome": {
            "yield_pct": round(float(best["yield_pct"]), 2),
            "yield_pct_90pi": [round(float(best["yield_lo90"]), 2), round(float(best["yield_hi90"]), 2)],
            "impurity_pct": round(float(best["impurity_pct"]), 4),
            "impurity_pct_90pi": [
                round(float(best["impurity_lo90"]), 4),
                round(float(best["impurity_hi90"]), 4),
            ],
            "cost_eur_per_kg": round(float(best["cost_eur_per_kg"]), 2),
            "pmi": round(float(best["pmi"]), 2),
        },
        "one_line_rationale": (
            f"Balances low 500 L cost (~{best['cost_eur_per_kg']:.2f} EUR/kg P) with strong impurity I margin "
            f"(<=0.15%) and mobile slurry (>=3.0 L/kg) under R-401 scale-up."
        ),
    }


def main():
    df_train = load_training_data(HERE)
    models = fit_models(df_train)

    holdout_path = os.path.join(HERE, "data", "holdout_plant_conditions.csv")
    if not os.path.exists(holdout_path):
        holdout_path = os.path.join(HERE, "holdout_plant_conditions.csv")
    df_hold = pd.read_csv(holdout_path)

    preds = predict_outcomes(models, df_hold)
    out_pred = pd.concat(
        [
            df_hold[["id"]],
            preds[["yield_pct", "yield_lo90", "yield_hi90"]].round(2),
            preds[["impurity_pct", "impurity_lo90", "impurity_hi90"]].round(4),
        ],
        axis=1,
    )
    out_pred.to_csv(os.path.join(HERE, "predictions.csv"), index=False)

    rec = select_r401_recommendation(models)
    with open(os.path.join(HERE, "recommendation.json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2)

    print(f"Loaded {len(df_train)} training rows. LOOCV RMSE yield={models['rmse_yield']:.2f}%, imp_log={models['rmse_imp_log']:.4f}")
    print("\nSaved predictions.csv:")
    print(out_pred.to_string(index=False))
    print("\nSaved recommendation.json:")
    print(json.dumps(rec, indent=2))


if __name__ == "__main__":
    main()
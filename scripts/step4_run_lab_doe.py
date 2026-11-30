"""Step 4: run 8 targeted 1 L lab experiments through the Deca API.

Reads   : YOUR_TOKEN.txt (next to this script), cleaned_lab_runs.csv
Writes  : lab_doe_results.csv  (every API response, saved after each run)
          all_lab_runs.csv     (cleaned_lab_runs.csv + the new runs;
                                cleaned_lab_runs.csv itself is never modified)

Re-running is safe for your budget: conditions already present in
lab_doe_results.csv are skipped. Delete that file to run them again.
The script stops at the first API error so no further credits are spent.
"""
import json
import os
import re
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tools.deca_client import Deca  # noqa: E402
from tools.economics import cost_per_kg  # noqa: E402

TOKEN_FILE = os.path.join(HERE, "YOUR_TOKEN.txt")
CLEANED = os.path.join(HERE, "cleaned_lab_runs.csv")
RESULTS = os.path.join(HERE, "lab_doe_results.csv")
ALL_RUNS = os.path.join(HERE, "all_lab_runs.csv")

SOURCE = "DOE-STEP4"
FIRST_RUN_NUM = 46  # cleaned data ends at L-045
KNOBS = ["T", "eq_B", "solvent", "t_dose", "cat"]

# (T, eq_B, solvent, t_dose, cat) -- all solvent >= 3.0 and t_dose >= 1.5
CONDITIONS = [
    (80.0, 1.05, 3.0, 1.5, 0.75),
    (82.0, 1.05, 3.0, 1.5, 0.75),
    (78.0, 1.05, 3.2, 1.5, 0.75),
    (80.0, 1.10, 3.0, 2.0, 1.00),
    (84.0, 1.08, 3.2, 2.0, 1.00),
    (76.0, 1.02, 3.0, 1.5, 0.75),
    (85.0, 1.12, 3.5, 2.0, 0.85),
    (80.0, 1.08, 3.0, 1.5, 0.75),
]

RESULT_COLS = ["run_id", "exp_id", "T", "eq_B", "solvent", "t_dose", "cat", "note",
               "status", "yield_pct", "impurity_pct", "residual_Pd_ppm",
               "cost_eur_500L", "raw_json"]
ALL_COLS = ["run_id", "source", "T", "eq_B", "solvent", "t_dose", "cat",
            "yield_pct", "impurity_pct", "residual_Pd_ppm"]


# --------------------------------------------------------------------------
# Response parsing. The result schema is found by key name, and the full raw
# response is saved too, so nothing is lost if a key is not recognised.
# --------------------------------------------------------------------------
def flatten(d, prefix=""):
    flat = {}
    if isinstance(d, dict):
        for k, v in d.items():
            key = f"{prefix}.{k}" if prefix else str(k)
            flat.update(flatten(v, key))
    else:
        flat[prefix] = d
    return flat


def find_number(resp, pattern):
    """First numeric value whose key matches pattern (ignores echoed conditions)."""
    for key, val in flatten(resp).items():
        k = key.lower()
        if k.startswith("conditions") or k.startswith("note"):
            continue
        if re.search(pattern, k):
            try:
                return float(val)
            except (TypeError, ValueError):
                continue
    return None


YIELD_PAT = r"yield"
IMP_PAT = r"imp"
PD_PAT = r"(^|[._])pd($|[._])|residual_?pd|pd_?icp|pd_?ppm"


def budget_text(status):
    flat = flatten(status)
    hits = {k: v for k, v in flat.items()
            if re.search(r"budget|credit|remaining|left", k.lower())}
    return json.dumps(hits if hits else status)


def fmt(x, nd=3):
    return "n/a" if x is None else f"{x:.{nd}f}"


def load_done():
    if os.path.exists(RESULTS):
        return pd.read_csv(RESULTS)
    return pd.DataFrame(columns=RESULT_COLS)


def save_row(done, row):
    done = pd.concat([done, pd.DataFrame([row])], ignore_index=True)
    done[RESULT_COLS].to_csv(RESULTS, index=False)
    return done


def write_all_runs(done):
    cleaned = pd.read_csv(CLEANED)
    new = pd.DataFrame({
        "run_id": done["run_id"],
        "source": SOURCE,
        **{k: done[k] for k in KNOBS},
        "yield_pct": done["yield_pct"],
        "impurity_pct": done["impurity_pct"],
        "residual_Pd_ppm": done["residual_Pd_ppm"],
    })[ALL_COLS]
    out = pd.concat([cleaned[ALL_COLS], new], ignore_index=True)
    out.to_csv(ALL_RUNS, index=False)
    return out


def main():
    api = Deca.from_token_file(TOKEN_FILE)
    done = load_done()
    done_keys = {tuple(round(float(r[k]), 4) for k in KNOBS) for _, r in done.iterrows()}

    print("API status before runs:", budget_text(api.status()))
    print(f"{len(done)} run(s) already saved in {os.path.basename(RESULTS)}\n")

    for i, cond in enumerate(CONDITIONS, start=1):
        key = tuple(round(v, 4) for v in cond)
        c = dict(zip(KNOBS, cond))
        if key in done_keys:
            print(f"[{i}/8] {c} already done, skipping")
            continue

        run_id = f"L-{FIRST_RUN_NUM + len(done):03d}"
        note = f"step4 DOE {i}/8"
        try:
            resp = api.lab(c, note=note)
            if isinstance(resp, dict) and resp.get("status") not in (None, "done") and "id" in resp:
                resp = api.wait(resp["id"], poll_s=5.0)
            status = api.status()
        except Exception as exc:
            print(f"[{i}/8] {c} FAILED: {exc}\nStopping; completed runs are saved.")
            break

        y = find_number(resp, YIELD_PAT)
        imp = find_number(resp, IMP_PAT)
        pdv = find_number(resp, PD_PAT)
        cost = cost_per_kg(c, y) if y is not None else None

        row = {
            "run_id": run_id,
            "exp_id": resp.get("id") if isinstance(resp, dict) else None,
            **c,
            "note": note,
            "status": resp.get("status") if isinstance(resp, dict) else None,
            "yield_pct": y,
            "impurity_pct": imp,
            "residual_Pd_ppm": pdv,
            "cost_eur_500L": cost,
            "raw_json": json.dumps(resp),
        }
        done = save_row(done, row)
        done_keys.add(key)

        print(f"[{i}/8] {run_id}  T={c['T']}  eq_B={c['eq_B']}  solvent={c['solvent']}  "
              f"t_dose={c['t_dose']}  cat={c['cat']}")
        print(f"       yield={fmt(y, 2)}  impurity I={fmt(imp)}  Pd={fmt(pdv, 2)} ppm  "
              f"est. 500 L cost={fmt(cost, 2)} EUR/kg  budget={budget_text(status)}")
        if y is None or imp is None:
            print("       WARNING: yield/impurity key not recognised; see raw_json in the CSV:")
            print("       " + json.dumps(resp)[:400])

    if len(done):
        out = write_all_runs(done)
        print(f"\nSaved {RESULTS}")
        print(f"Saved {ALL_RUNS} ({len(out)} rows); cleaned_lab_runs.csv left unchanged")
    else:
        print("\nNo runs completed; nothing written.")


if __name__ == "__main__":
    main()
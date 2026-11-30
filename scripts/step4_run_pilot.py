"""Step 4b: run Pilot #1 (50 L) through the Deca API, budget-safe.

Reads   : YOUR_TOKEN.txt
Writes  : pilot_results.csv

Budget safety
  * A pilot takes ~90 min. api.pilot() returns a 'running' job; api.wait() polls it.
  * The experiment id is saved to pilot_results.csv (status 'running') the moment the
    pilot is submitted. If the script dies or is interrupted while waiting, re-running
    RESUMES waiting on that same experiment instead of submitting a new one.
  * Runs already 'done' in pilot_results.csv are skipped.
  * Any exception stops the script immediately; nothing further is submitted.

Usage:
    python step4_run_pilot.py             # run / resume Pilot #1
    python step4_run_pilot.py --dry-run   # show what would happen, spend nothing
"""
import json
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tools.deca_client import Deca  # noqa: E402
from tools.economics import cost_per_kg  # noqa: E402

TOKEN_FILE = os.path.join(HERE, "YOUR_TOKEN.txt")
RESULTS = os.path.join(HERE, "pilot_results.csv")
POLL_S = 60.0
KNOBS = ["T", "eq_B", "solvent", "t_dose", "cat"]

# (T, eq_B, solvent, t_dose, cat, note)
CONDITIONS = [
    (78.0, 1.05, 3.2, 1.5, 0.75, "Pilot #1 (validated in lab L-048)"),
]

# Lab reference for Pilot #1 (L-048), printed for comparison
LAB_REF = dict(yield_pct=95.80, impurity_pct=0.119, residual_Pd_ppm=3.60, cost_eur_500L=70.47)

RESULT_COLS = ["run_id", "exp_id", "T", "eq_B", "solvent", "t_dose", "cat", "note",
               "status", "yield_pct", "impurity_pct", "residual_Pd_ppm",
               "cost_eur_500L", "raw_json"]

YIELD_PAT = r"yield"
IMP_PAT = r"imp"
PD_PAT = r"(^|[._])pd($|[._])|residual_?pd|pd_?icp|pd_?ppm"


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
    """First numeric value whose key matches pattern (ignores echoed conditions/note)."""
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


def budget_text(status):
    flat = flatten(status)
    hits = {k: v for k, v in flat.items()
            if re.search(r"budget|credit|remaining|left|slot", k.lower())}
    return json.dumps(hits if hits else status)


def fmt(x, nd=3):
    return "n/a" if x is None else f"{x:.{nd}f}"


def load():
    if os.path.exists(RESULTS):
        return pd.read_csv(RESULTS)
    return pd.DataFrame(columns=RESULT_COLS)


def save(df):
    df[RESULT_COLS].to_csv(RESULTS, index=False)


def find_row(df, cond):
    """Index of an existing row with the same conditions, else None."""
    if df.empty:
        return None
    m = np.ones(len(df), dtype=bool)
    for k, v in zip(KNOBS, cond):
        m &= np.isclose(df[k].astype(float).to_numpy(), v)
    idx = df.index[m]
    return idx[0] if len(idx) else None


def report(c, row):
    y, imp, pdv, cost = (row["yield_pct"], row["impurity_pct"],
                         row["residual_Pd_ppm"], row["cost_eur_500L"])
    y, imp, pdv, cost = [None if pd.isna(v) else float(v) for v in (y, imp, pdv, cost)]
    print(f"  condition : {c}")
    print(f"  yield_pct={fmt(y, 2)}   impurity_pct={fmt(imp)}   "
          f"residual_Pd_ppm={fmt(pdv, 2)}   est. 500 L cost={fmt(cost, 2)} EUR/kg P")
    print(f"  lab ref   : yield={LAB_REF['yield_pct']}  impurity={LAB_REF['impurity_pct']}  "
          f"Pd={LAB_REF['residual_Pd_ppm']}  cost={LAB_REF['cost_eur_500L']}")
    print(f"  raw_json  : {str(row['raw_json'])[:500]}")
    if y is None or imp is None:
        print("  WARNING: yield/impurity key not recognised; check raw_json above.")


def finish(df, idx, c, resp, api):
    """Parse a completed response, store it in row idx, print the report."""
    y = find_number(resp, YIELD_PAT)
    imp = find_number(resp, IMP_PAT)
    pdv = find_number(resp, PD_PAT)
    df.loc[idx, "status"] = resp.get("status", "done") if isinstance(resp, dict) else "done"
    df.loc[idx, "yield_pct"] = y
    df.loc[idx, "impurity_pct"] = imp
    df.loc[idx, "residual_Pd_ppm"] = pdv
    df.loc[idx, "cost_eur_500L"] = cost_per_kg(c, y) if y is not None else None
    df.loc[idx, "raw_json"] = json.dumps(resp)
    save(df)  # log immediately after completion
    report(c, df.loc[idx])
    print("  budget    :", budget_text(api.status()))
    return df


def main():
    dry = "--dry-run" in sys.argv
    api = Deca.from_token_file(TOKEN_FILE)
    print("API status:", budget_text(api.status()))
    df = load()

    for cond in CONDITIONS:
        c = dict(zip(KNOBS, cond[:5]))
        note = cond[5]
        idx = find_row(df, cond[:5])
        print(f"\n== {note} ==")

        if idx is not None and str(df.loc[idx, "status"]) == "done":
            print(f"  already done ({df.loc[idx, 'run_id']}), skipping; no pilot slot spent")
            report(c, df.loc[idx])
            continue

        if idx is not None:  # submitted earlier but never completed: resume, don't resubmit
            exp_id = int(df.loc[idx, "exp_id"])
            print(f"  experiment {exp_id} was already submitted; resuming wait (no new slot)")
            if dry:
                print("  [dry-run] would wait on that experiment")
                continue
        else:
            if dry:
                print(f"  [dry-run] would submit ONE pilot: {c}")
                continue
            sub = api.pilot(c, note=note)
            if not isinstance(sub, dict) or "id" not in sub:
                print("  Submit response had no experiment id; STOPPING. Raw response:")
                print("  " + json.dumps(sub)[:500])
                sys.exit(1)
            exp_id = sub["id"]
            idx = len(df)
            df.loc[idx, RESULT_COLS] = [f"P-{idx + 1:03d}", exp_id, *cond[:5], note,
                                        sub.get("status", "running"),
                                        None, None, None, None, json.dumps(sub)]
            save(df)  # exp id on disk BEFORE the long wait
            print(f"  submitted experiment {exp_id} (status {sub.get('status', 'running')}); "
                  f"waiting (~90 min, polling every {POLL_S:.0f}s)")
            if sub.get("status") == "done":
                df = finish(df, idx, c, sub, api)
                continue

        resp = api.wait(exp_id, poll_s=POLL_S)
        df = finish(df, idx, c, resp, api)

    print(f"\nResults file: {RESULTS}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted. If a pilot was already submitted its id is saved in "
              "pilot_results.csv; re-running resumes it without spending another slot.")
        sys.exit(130)
    except Exception as exc:  # stop immediately, spend nothing more
        print(f"\nERROR: {exc}\nStopping. Nothing further was submitted. "
              "Any already-submitted experiment will be resumed on re-run.")
        sys.exit(1)
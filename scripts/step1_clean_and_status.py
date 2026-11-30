"""Step 1: clean data/lab_runs.csv and append the July ELN runs.

Output: cleaned_lab_runs.csv with columns
    run_id,source,T,eq_B,solvent,t_dose,cat,yield_pct,impurity_pct,residual_Pd_ppm
"""
import os
import re
import sys

import pandas as pd

INPUT_CANDIDATES = ["data/lab_runs.csv", "lab_runs.csv"]
OUTPUT = "cleaned_lab_runs.csv"
COLUMNS = ["run_id", "source", "T", "eq_B", "solvent", "t_dose", "cat",
           "yield_pct", "impurity_pct", "residual_Pd_ppm"]

# Rule 2: invalid / off-spec runs
EXCLUDE = {
    "L-015": "wrong solvent (THF)",
    "L-022": "missing B_equiv",
    "L-026": "bad catalyst lot",
    "L-031": "100 C Pd black decomposition",
}

# Source labels for the pre-July rows
SRC_DEFAULT = "ELN"
SRC_PAPER = "paper-notebook"

NUM = r"[-+]?\d*\.?\d+"


def parse_temp(val):
    """Rule 3: T_set -> degrees C. Fahrenheit values are converted."""
    s = str(val).strip()
    m = re.search(NUM, s)
    if not m:
        return float("nan")
    x = float(m.group())
    is_f = bool(re.search(r"(°\s*F|\bF\b|F$)", s, flags=re.I)) and "C" not in s.upper()
    if is_f:
        x = (x - 32) * 5 / 9
    return round(x, 1)


def parse_cat(val):
    """Rule 4: cat_loading -> mol%. '1 mol%' -> 1.0, '0.015 eq' / 0.015 -> 1.5."""
    s = str(val).strip().lower()
    m = re.search(NUM, s)
    if not m:
        return float("nan")
    x = float(m.group())
    if "%" in s:
        return round(x, 4)

    return round(x * 100, 4)


def parse_dose_hours(val):
    """Rule 5: B_addition -> hours. '30min', '0.5 h', 'dropwise ~1 h', '120 min'."""
    s = str(val).strip().lower()
    m = re.search(NUM, s)
    if not m:
        return float("nan")
    x = float(m.group())
    if re.search(r"min", s):
        x /= 60.0
    return round(x, 4)


def parse_solvent(row):
    """Rule 6: numeric solvent (L/kg) else solvent_vol_mL / mass_A_g."""
    try:
        return round(float(row["solvent"]), 2)
    except (TypeError, ValueError):
        return round(float(row["solvent_vol_mL"]) / float(row["mass_A_g"]), 2)


def parse_impurity(row):
    """Rule 7: area%; L-038 was entered in ppm -> divide by 10000."""
    x = float(row["HPLC_imp_I_area%"])
    if row["run_id"] == "L-038":
        x = x / 10000.0
    return round(x, 4)


def load_raw():
    for path in INPUT_CANDIDATES:
        if os.path.exists(path):
            return pd.read_csv(path, dtype={"solvent": str})
    sys.exit(f"Could not find input CSV (tried: {INPUT_CANDIDATES})")


def clean(raw):
    df = raw.copy()

    # Rule 1: L-017 duplicate -> keep only the corrected paper-notebook row (89.9)
    is_l017 = df["run_id"] == "L-017"
    drop_l017 = is_l017 & ~df["HPLC_assay_yield_%"].round(1).eq(89.9)
    df = df[~drop_l017]

    # Rule 2: exclusions
    df = df[~df["run_id"].isin(EXCLUDE)]

    out = pd.DataFrame({
        "run_id": df["run_id"],
        "source": [SRC_PAPER if r == "L-017" else SRC_DEFAULT for r in df["run_id"]],
        "T": df["T_set"].map(parse_temp),
        "eq_B": df["B_equiv"].astype(float),
        "solvent": df.apply(parse_solvent, axis=1),
        "t_dose": df["B_addition"].map(parse_dose_hours),
        "cat": df["cat_loading"].map(parse_cat),
        "yield_pct": df["HPLC_assay_yield_%"].astype(float),
        "impurity_pct": df.apply(parse_impurity, axis=1),
        "residual_Pd_ppm": df["Pd_ICP_ppm"].astype(float),
    })
    return out[COLUMNS]


def july_runs():
    """Rule 8: L-041..L-045, source ELN-0702."""
    rows = [
        ("L-041", 80.0, 1.05, 795.0 / 132.7, 0.50, 2.0, 98.5, 0.092, 10.0),
        ("L-042", 80.0, 1.30, 595.0 / 238.1, 1.00, 2.5, 98.4, 0.595, None),
        ("L-043", 75.0, 1.30, 700.0 / 175.4, 0.75, 0.75, 97.9, 0.158, 3.2),
        ("L-044", 85.0, 1.00, 770.0 / 153.8, 1.00, 1.0, 95.0, 0.116, None),
        ("L-045", 95.0, 1.20, 645.0 / 215.8, 0.75, 1.5, 98.9, 0.954, 7.1),
    ]
    df = pd.DataFrame(rows, columns=[c for c in COLUMNS if c != "source"])
    df["solvent"] = df["solvent"].round(2)
    df.insert(1, "source", "ELN-0702")
    df["residual_Pd_ppm"] = df["residual_Pd_ppm"].astype(float)
    return df[COLUMNS]


def main():
    raw = load_raw()
    cleaned = clean(raw)
    final = pd.concat([cleaned, july_runs()], ignore_index=True)
    final.to_csv(OUTPUT, index=False)

    print(f"Total rows: {len(final)}")

    l017 = final[final["run_id"] == "L-017"]
    ok_017 = len(l017) == 1 and abs(l017["yield_pct"].iloc[0] - 89.9) < 1e-9
    print(f"L-017 appears {len(l017)}x, yield_pct = "
          f"{l017['yield_pct'].tolist()}  -> {'OK' if ok_017 else 'FAIL'}")

    l038 = final[final["run_id"] == "L-038"]
    ok_038 = len(l038) == 1 and abs(l038["impurity_pct"].iloc[0] - 0.402) < 1e-9
    print(f"L-038 impurity_pct = {l038['impurity_pct'].tolist()}  -> "
          f"{'OK' if ok_038 else 'FAIL'}")

    print(f"\nSaved {OUTPUT}\n")
    with pd.option_context("display.max_rows", None, "display.width", 200):
        print(final.to_string(index=False))

    if not (ok_017 and ok_038):
        sys.exit(1)


if __name__ == "__main__":
    main()
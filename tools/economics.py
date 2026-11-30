"""Client cost model for step DP-7. These are the exact functions used for scoring."""

MW_A, MW_B, MW_P = 0.180, 0.120, 0.282   # kg/mol
RHO_SOLV, RHO_A, RHO_B = 0.85, 1.20, 1.00  # kg/L
CAT_MW = 0.450                           # kg/mol
WORKUP_BASE, WORKUP_PER_L = 2.0, 1.0
PRICE = dict(A=40.0, B=25.0, solvent=4.0, cat=450.0, waste=0.6, co2=0.09)  # EUR/kg
CO2_PER_KG_SOLVENT = 2.6
REACTOR_EUR_PER_H = 450.0
FIXED_CYCLE_H = 4.0
WORKING_VOLUME_L = {"lab": 1.0, "pilot": 50.0, "plant": 500.0}


def batch_size_kgA(scale: str, solvent: float, eq_B: float) -> float:
    """kg of A charged so that the end-of-dosing volume equals the working volume."""
    V = WORKING_VOLUME_L[scale]
    return V / (solvent + 1.0 / RHO_A + eq_B * (MW_B / MW_A) / RHO_B)


def _inputs_per_kgA(c: dict) -> float:
    m_solv = c["solvent"] * RHO_SOLV
    m_cat = (c["cat"] / 100.0) * CAT_MW / MW_A
    return 1.0 + c["eq_B"] * MW_B / MW_A + m_solv + m_cat + WORKUP_BASE + WORKUP_PER_L * c["solvent"]


def pmi(c: dict, yield_pct: float) -> float:
    """Process mass intensity, kg input per kg P."""
    return _inputs_per_kgA(c) / max((yield_pct / 100.0) * MW_P / MW_A, 1e-9)


def cost_per_kg(c: dict, yield_pct: float) -> float:
    """Cost of goods in EUR per kg P for a batch in plant reactor R-401."""
    kgP = max((yield_pct / 100.0) * MW_P / MW_A, 1e-9)
    m_solv = c["solvent"] * RHO_SOLV
    m_cat = (c["cat"] / 100.0) * CAT_MW / MW_A
    waste = _inputs_per_kgA(c) - kgP
    materials = (PRICE["A"] + PRICE["B"] * c["eq_B"] * MW_B / MW_A + PRICE["solvent"] * m_solv
                 + PRICE["cat"] * m_cat + PRICE["waste"] * waste
                 + PRICE["co2"] * CO2_PER_KG_SOLVENT * m_solv)
    batch_kgP = batch_size_kgA("plant", c["solvent"], c["eq_B"]) * kgP
    reactor = REACTOR_EUR_PER_H * (FIXED_CYCLE_H + c["t_dose"]) / batch_kgP
    return materials / kgP + reactor


if __name__ == "__main__":
    c = dict(T=80, eq_B=1.1, solvent=3.0, t_dose=1.0, cat=1.0)
    print("batch kg A (plant):", round(batch_size_kgA("plant", 3.0, 1.1), 1))
    print("cost at 95 % yield:", round(cost_per_kg(c, 95.0), 2), "EUR/kg P")
    print("PMI  at 95 % yield:", round(pmi(c, 95.0), 2))

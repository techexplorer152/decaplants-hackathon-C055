# Materials, physical data and economics

## Physical data

| Substance | Role | MW (g/mol) | Density | Notes |
|---|---|---|---|---|
| A | limiting reagent | 180 | 1.20 kg/L (solid) | charged first |
| B | reagent | 120 | 1.00 kg/L | liquid, dosed at 20 °C |
| P | product | 282 | — | crystallises from the reaction mass above ~1.2 M |
| I | impurity (P + B adduct) | 384 | — | not purged downstream |
| 2-MeTHF | solvent | — | 0.85 kg/L | |
| Pd catalyst | Pd complex | 450 | — | charged as solid |

Reaction mass heat capacity ≈ 1.85 kJ/kg/K. Heat of reaction: see the calorimetry entry in the ELN.

## Cost of goods (the client's formula, used for scoring)

All amounts are per kg A charged. `y` is the assay yield as a fraction.

```
kg P per kg A          = y * 282/180
m_solvent              = solvent * 0.85
m_cat                  = (cat/100) * 450/180
inputs (kg/kg A)       = 1 + eq_B*120/180 + m_solvent + m_cat + 2.0 + 1.0*solvent
                          (2.0 kg fixed aqueous workup + 1.0 kg wash water per L solvent)
waste (kg/kg A)        = inputs - kg P per kg A

materials (€/kg A)     = 40*1 + 25*eq_B*120/180 + 4.0*m_solvent + 450*m_cat
                          (2-MeTHF at €4/kg and Pd complex at €450/kg are NET prices,
                           after the client's solvent recovery and Pd refining credit)
                          + 0.60*waste + 0.09 * 2.6 * m_solvent
                          (2.6 kg CO2 per kg 2-MeTHF incinerated, carbon at €90/t)

reactor (€/batch)      = 450 €/h * (4.0 h fixed + t_dose)
                          (charge/heat 1 h + hold 2 h + quench/sample/drain 1 h)
batch kg P             = batch_size_kgA(R-401) * kg P per kg A

COST (€/kg P)          = materials / (kg P per kg A) + reactor / batch kg P
```

**PMI** (process mass intensity, kg input per kg P) = inputs / (kg P per kg A). Report it in your memo. The client tracks it as its sustainability KPI.

Reference implementation: `tools/economics.py`. If this text and the code ever disagree, the code is what we score with.

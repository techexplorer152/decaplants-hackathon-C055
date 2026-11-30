ELN-0412_RC1_calorimetry.md:

"# ELN-0412 — Reaction calorimetry (RC1e), 1 L
Author: SDA · Date: 2026-04-14 · Project: DP-7 coupling step

Recipe: A in 2-MeTHF (3.0 L/kg), 1.0 mol% Pd, 80 °C, B (1.10 eq) dosed over 60 min, 2 h hold.

Results
- Heat of reaction ΔH_r = -193 kJ per mol B consumed (±4%).
- Heat flow tracks the dosing profile closely; noticeable accumulation: ~29% of the B dosed is still unreacted at the end of the feed (80 °C, 1 h feed), more at lower T or lower Pd.
- Adiabatic temperature rise for the full batch at 3.0 L/kg: ΔT_ad ≈ 135 K.
- cp of reaction mass ≈ 1.85 kJ/kg/K.

Comment (SDA): exotherm is significant, but in the RC1 we never saw more than +0.4 K deviation from setpoint. Safe at lab scale."


ELN-0431_dosing_time_study.md:

"# ELN-0431 — Effect of B dosing time
Author: JRK · Date: 2026-04-30

Compared L-011 (B over 30 min) and L-012 (B over 3 h), otherwise identical (85 °C, 1.10 eq, 3.0 L/kg, 1.0 mol%).

| run | dosing | yield | imp I |
|---|---|---|---|
| L-011 | 30 min | 98.7 | 0.248 |
| L-012 | 3 h | 99.1 | 0.266 |

Conclusion (JRK): dosing time has no meaningful effect on yield or impurity. **Recommend 30 min addition for the plant to save reactor time.**"


ELN-0457_slurry_behaviour.md:

"# ELN-0457 — Solvent ratio and slurry behaviour
Author: MLB · Date: 2026-05-12

P starts to crystallise during the hold above ~1.2 M. Observations:
- 2.0 L/kg: very thick, overhead stirrer at max torque, conversion stalls (lumps of A coated with product found on reactor wall).
- 2.5 L/kg: thick but stirrable at 1 L; conversion noticeably slower.
- ≥ 3.0 L/kg: mobile slurry, no issue.

Note: plant agitator is a retreat-curve impeller (glass-lined). Vendor says mixing will be "worse than lab" for thick slurries but gave no numbers."


ELN-0503_impurity_ID.md:

"# ELN-0503 — Identification of impurity I
Author: TPN · Date: 2026-05-20

LC-MS + NMR: I is the bis-adduct formed from P + B (M = 384 g/mol).
- Forms faster at higher temperature (much more sensitive to T than the main reaction).
- Increases with B excess and with longer time at temperature after dosing.
- Small Pd-catalysed contribution: spiking extra Pd into a finished batch increases I slowly.
- Not purged by crystallisation (co-crystallises). **Spec for I in isolated P: ≤ 0.15 area% — in-process value is a good proxy.**
HPLC: LOQ 0.02 area%, response factor I/P ≈ 1.0, repeatability ±5% relative."


ELN-0518_Pd_removal.md:

"# ELN-0518 — Residual Pd after scavenging
Author: SDA · Date: 2026-05-28

Standard workup + thiol-silica scavenger (fixed 5 wt%).
Residual Pd in isolated P (ICP-MS) scales ~linearly with Pd loading: roughly 4.5–4.7 ppm per mol% Pd charged; slightly higher at high dilution.
Customer limit: **Pd ≤ 10 ppm** in isolated P. A second scavenger pass is not allowed in the registered process."


ELN-0526_high_T.md:

"# ELN-0526 — High-temperature run
Author: JRK · Date: 2026-06-03

L-031 at 100 °C: fast start, then reaction slowed; mixture dark brown, black precipitate (Pd black) at the end.
Catalyst does not survive long above ~95 °C. Avoid."


ELN-0602_THF_run.md:

"# ELN-0602 — Solvent substitution
Author: MLB · Date: 2026-06-10

L-015 run in THF (2-MeTHF out of stock). Reaction slower, different solubility of P.
Do not use for the 2-MeTHF process model."


ELN-0611_catalyst_lot.md:

"# ELN-0611 — Catalyst lot investigation
Author: TPN · Date: 2026-06-18

L-026 low conversion. Root cause: Pd lot 24-118 from the new supplier has lower activity (assay OK, but ligand ratio off). Lot quarantined. All plant campaigns will use the qualified supplier."


ELN-0620_data_cleanup.md:

"# ELN-0620 — Data cleanup notes (incomplete)
Author: SDA · Date: 2026-06-25

- Some early entries have temperature in °F (old thermostat export).
- A few catalyst loadings were recorded as equivalents, not mol%.
- One run was re-entered from the paper notebook and may contain a typo; the paper value is the correct one.
- One HPLC result was copied from a report that uses ppm.
TODO: fix the master sheet. (Not done yet.)"


ELN-0702_runs_not_in_master_sheet.md:

"# ELN-0702 — Runs from July (master sheet not updated)
Author: various

## L-041 (2026-07-01, MLB)
Charged 132.7 g A in 795 mL 2-MeTHF, Pd 2 mol%. Heated to 80 °C, added B (1.05 eq) over 0.5 h, held 2 h. IPC (HPLC): P 98.5 % assay yield, I 0.092 area%, A 1.49 %. Pd in isolated P: 10.0 ppm.  Not yet transferred to the master sheet.

## L-042 (2026-07-04, MLB)
Charged 238.1 g A in 595 mL 2-MeTHF, Pd 2.5 mol%. Heated to 80 °C, added B (1.3 eq) over 60min, held 2 h. IPC (HPLC): P 98.4 % assay yield, I 0.595 area%, A 0.66 %.

## L-043 (2026-07-08, JRK)
Charged 175.4 g A in 700 mL 2-MeTHF, Pd 0.75 mol%. Heated to 75 °C, added B (1.3 eq) over 45 min, held 2 h. IPC (HPLC): P 97.9 % assay yield, I 0.158 area%, A 1.33 %. Pd in isolated P: 3.2 ppm.

## L-044 (2026-07-11, JRK)
Charged 153.8 g A in 770 mL 2-MeTHF, Pd 1 mol%. Heated to 85 °C, added B (1 eq) over 60min, held 2 h. IPC (HPLC): P 95.0 % assay yield, I 0.116 area%, A 4.41 %.

## L-045 (2026-07-14, TPN)
Charged 215.8 g A in 645 mL 2-MeTHF, Pd 1.5 mol%. Heated to 95 °C, added B (1.2 eq) over 45min, held 2 h. IPC (HPLC): P 98.9 % assay yield, I 0.954 area%, A 0.0 %. Pd in isolated P: 7.1 ppm."


ELN-0715_pilot_handover.md:

"# ELN-0715 — Notes for pilot handover
Author: JRK · Date: 2026-07-15

Pilot plant (50 L, R-201) campaign of 3 batches planned. Recipe proposed from lab: 30–60 min B addition.
Pilot team asked for heat-load estimate; sent them ΔH_r from ELN-0412."


ELN-0801_pilot_debrief.md:

"# ELN-0801 — Pilot debrief (draft)
Author: JRK · Date: 2026-08-01

All three pilot batches met yield. PB-02 had a slightly higher impurity — probably raw-material variation.
Operator mentioned something about the jacket on PB-02, see batch record.
Next step: transfer to the 630 L plant reactor R-401 (500 L working volume)."


ELN-0812_cost_basis.md:

"# ELN-0812 — Cost basis from the client (for information)
Author: business team

The client compares offers on cost of goods per kg P. See CHALLENGE.md, section "Objective" — the formula there is the one the client uses."



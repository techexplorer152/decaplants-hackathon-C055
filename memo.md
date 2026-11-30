# DP-7 → R-401 plant recipe: recommendation

**To:** Tech Transfer Engineer
**From:** DP-7 Process & Scale-Up Team
**Date:** 30 November 2026

## Recommendation

We recommend running the first R-401 batch at these settings:

| Parameter       | Setpoint   |
|-----------------|------------|
| Temperature     | 80 °C      |
| B charge        | 1.02 eq    |
| 2-MeTHF         | 3.0 L/kg   |
| B dose time     | 1.0 h      |
| Pd catalyst     | 0.75 mol%  |

Predicted performance, with 90% prediction intervals in brackets:

|              | Predicted                    | Spec      |
|--------------|------------------------------|-----------|
| Yield        | 94.4% [86.1–100]             | ≥ 90.0%   |
| Impurity I   | 0.097% [0–0.26]              | ≤ 0.15%   |
| Residual Pd  | ~3.6 ppm (50 L pilot value)  | ≤ 10 ppm  |
| Cost         | 68.42 €/kg P                 |           |
| PMI          | 6.25                         |           |

## Why this recipe

This is the cheapest setpoint we found that meets every spec on the nominal predictions. At 500 L scale it comes to 68.42 €/kg P (PMI 6.25, about 110.8 kg of A per batch). At 0.75 mol% Pd, we expect residual Pd to stay under 10 ppm with a single scavenger pass.

The other settings keep us away from the two problems we saw in the lab. The first is slurry thickening. At 2.0–2.5 L/kg solvent we got lumps on the vessel walls, and P starts to crystallize above about 1.2 M. So 3.0 L/kg is the minimum, not a safety margin. The second is Impurity I, the bis-adduct of P and B, which increases with both temperature and excess B. Holding B at 1.02 eq and T at 80 °C keeps it down.

The model was trained on 50 runs, including the L-046 to L-053 DOE and the 50 L pilot (exp 360). Exp 360 ran at 78 °C, 1.05 eq B, 3.2 L/kg, a 1.5 h dose and 0.75 mol% Pd. It gave 95.5% yield, 0.115% Impurity I, 3.6 ppm Pd and 70.69 €/kg P. If we want more headroom on Impurity I, those conditions are a proven fallback for an extra 2.28 €/kg P.

## What could go wrong on the first plant batch, and how we'd see it early

**Impurity I creeping up.** Impurity I co-crystallizes with P, so isolation won't purge it. It rises with temperature, excess B and time at temperature. Watch the IPC results. If Impurity I trends above 0.10–0.12%, or T or the B flow meter drifts during dosing or the hold, tighten B metering, shorten the hold, or drop to 78 °C.

**Heat removal and B accumulation.** R-401 has a tempered-water jacket only: 30 °C minimum, no brine, and U ≈ 220 W/m²K before any fouling or viscosity effects. The reaction releases 193 kJ per mol of B, which is an adiabatic temperature rise of about 135 K at 3.0 L/kg. Unreacted B also builds up during dosing. Warning signs are the jacket sitting near 30 °C, T_r – T_j widening, or T climbing above setpoint. If you see any of these, slow the B feed. The dose can be stretched to 1.5–4 h.

**Mixing and slurry thickening.** R-401's retreat-curve impeller mixes less intensely than lab equipment (25–30 s mixing time in water), and it gets worse as the slurry thickens. This can stall conversion or form wall lumps. The first signs would be a jump in stirrer torque or current, or conversion lagging on IPC. If that happens, confirm the full 3.0 L/kg of solvent went in, and check agitation and raw-material lots.

**High residual Pd or dead catalyst.** The likely causes are an unqualified Pd lot or overheating, since Pd black forms above about 95 °C. Use qualified Pd lots only, keep T at or below 80–85 °C, and confirm Pd by ICP-MS after the scavenger pass.

## Confidence and main assumptions

We're moderately confident in the nominal result, but the intervals are wide. Yield is ±8.4%, and the top of the Impurity I interval (0.26%) is above spec. Three things drive that width:
- model error (LOOCV RMSE of 5.08% on yield and 0.087 on log1p Impurity I)
- the 1 L → 50 L → 500 L scale-up
- fitting a linear Ridge model to impurity behavior that isn't really linear

A first-batch Impurity I failure is a real possibility, which is why the IPC monitoring above matters.

We're also assuming that:
- R-401 uses qualified Pd only (we excluded L-026, lot 24-118, and the L-015 THF run from the model)
- 3.0 L/kg solvent gives adequate mixing at plant scale
- IPC Impurity I reflects isolated P (LOQ 0.02%, ±5% repeatability)
- economics.py is the reference for cost and PMI

## What we'd do next with more budget

First, run a 50 L confirmation batch at exactly the R-401 setpoint, logging heat flow and jacket temperature and checking raw-material lots. Then, once there is more 50 L and 500 L data, refit with a nonlinear model such as a Gaussian process or splines to get tighter and more realistic intervals.
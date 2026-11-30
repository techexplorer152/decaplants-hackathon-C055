# Equipment data

All three reactors are jacketed, stirred tank reactors. B is dosed with a calibrated pump at a constant rate, at 20 °C. The temperature controller manipulates the jacket temperature to hold the reactor at its setpoint, within the limits of the jacket utility.

**Batch-size rule (all scales):** the charge of A is chosen so the liquid volume at the **end of dosing** equals the working volume:

```
kg_A = V_working / ( solvent + 1/1.20 + eq_B * (0.120/0.180) / 1.00 )
```
where `solvent` is in L/kg A, 1.20 kg/L is the density of A and 1.00 kg/L the density of B. This is implemented in `tools/economics.py` → `batch_size_kgA()`.

## Lab reactor R-01 (1 L)
- Jacketed glass, 1.0 L working volume, overhead stirrer with pitched-blade turbine.
- Thermostat (Huber): jacket range −10 to 150 °C, high cooling power for this size.
- U (from water trial) ≈ 250 W/m²/K; wetted heat-transfer area at 1 L ≈ 0.060 m².
- Mixing time (water, 400 rpm, iodine decolourisation) ≈ 2 s.

## Pilot reactor R-201 (63 L nominal, 50 L working)
- Glass-lined steel, retreat-curve impeller, 1 baffle.
- Jacket service: **cooling water, minimum supply 25 °C**; steam for heating.
- U (from water trial) ≈ 200 W/m²/K; wetted heat-transfer area at 50 L ≈ 0.32 m².
- Mixing time (water, vendor estimate) ≈ 8–10 s.

## Plant reactor R-401 (630 L nominal, 500 L working)
- Glass-lined steel, retreat-curve impeller, 1 baffle.
- Jacket service: **tempered-water loop, minimum supply 30 °C**. There's no brine on this reactor; the reactor with brine (R-402) is booked for another product.
- U (from water trial) ≈ 220 W/m²/K; wetted heat-transfer area at 500 L ≈ 2.2 m².
- Mixing time (water, vendor estimate) ≈ 25–30 s.
- Note from site engineering: process-side U values are usually somewhat lower than water-trial values, because of viscosity and fouling. The site has no measured process U for this product.

## Analytics (all scales)
- HPLC: assay yield of P (±0.4 % absolute repeatability, a bit worse on plant samples). Impurity I in area %, LOQ 0.02 %, ±5 % relative repeatability.
- ICP-MS: residual Pd in isolated P, ±6 % relative.
- Reactor temperature probes: ±0.2 °C.

# DecaPlants ML Hackathon — "Scale it or fail it"

**Window:** Friday 27 November 2026, 10:00 → Monday 30 November 2026, 18:00 (Paris time)
**Format:** individual · laptop-scale compute · any tools allowed (including AI assistants)
**Expected effort:** 10–12 focused hours. You don't need the whole window. Deciding what to spend your time on is part of the test.

---

## 1. The situation

This challenge is how we choose DecaPlants' Chief Product Officer. Imagine you've just joined as our technical product lead. Our first client is a European CDMO (contract development and manufacturing organisation). It's anonymised here.

The client developed step **DP-7** of an API (active pharmaceutical ingredient) synthesis in the lab. A pilot campaign was run at 50 L. **Next month the step moves to the client's 630 L plant reactor R-401, at 500 L working volume.** Our tech transfer engineer has to sign off the plant recipe, and wants a recommendation from you that is backed by evidence. What you build here (data handling, models, the experiment strategy, the memo) is also a first look at how you'd shape DecaOS, our product.

The chemistry is a semi-batch, Pd-catalysed coupling in 2-MeTHF:

```
A + B  --Pd-->  P          (desired product)
P + B  ------>  I          (impurity, bis-adduct)
```

The recipe is fixed apart from five variables. Charge A, 2-MeTHF and the catalyst; heat to the setpoint; dose B at a constant rate over `t_dose`; hold for 2 h at the setpoint; quench; standard workup.

| Variable | Key | Allowed range | Unit |
|---|---|---|---|
| Reaction temperature (setpoint) | `T` | 60 – 100 | °C |
| B equivalents | `eq_B` | 1.00 – 1.50 | mol B / mol A |
| Solvent ratio | `solvent` | 2.0 – 8.0 | L 2-MeTHF / kg A |
| B dosing time | `t_dose` | 0.5 – 6.0 | h |
| Catalyst loading | `cat` | 0.5 – 3.0 | mol % Pd |

The batch size at any scale is set so the reactor is at its working volume at the end of dosing (see `docs/equipment.md` and `tools/economics.py`).

## 2. Objective and constraints

**Minimise cost of goods (€ per kg P) for a batch in plant reactor R-401**, subject to:

| Constraint | Limit | Why |
|---|---|---|
| Assay yield of P (in-process HPLC) | ≥ 90.0 % | registered process |
| Impurity I (HPLC area %) | ≤ 0.15 % | not purged downstream; client specification |
| Residual Pd in isolated P | ≤ 10 ppm | client specification |
| B dosing time | ≤ 4.0 h | shift pattern: the batch must finish within one 8 h shift |

The client's cost formula is in `docs/materials_and_economics.md` and is implemented in `tools/economics.py`. **We score with exactly that function.** It covers raw materials, catalyst, solvent, waste disposal, CO₂ from solvent incineration, and reactor time.

A batch that fails any constraint is a failed batch. For the client, a failed batch costs far more than any saving.

## 3. What you have

```
data/
  lab_runs.csv                    lab master sheet (1 L reactor), as exported
  eln/                            electronic lab notebook entries
  pilot_batch_records/            three 50 L pilot batch records
  holdout_plant_conditions.csv    10 plant batches the client will run (you predict them)
docs/
  equipment.md                    lab, pilot and plant reactor data
  materials_and_economics.md      physical data, prices, cost formula, PMI
  api.md                          experiment API
tools/
  economics.py                    cost of goods / PMI / batch size (the scoring functions)
  deca_client.py                  minimal Python client for the API
submission_template/
YOUR_TOKEN.txt                    your personal API token (keep it private)
```

The data was collected by busy people over several months. Treat it the way you'd treat real plant and lab data.

**Every candidate's pack is different.** Each of you has slightly different data and a slightly different process behind the API. Sharing results won't help anyone.

### Experiment budget (via the API)

| Experiment | Budget | Turnaround |
|---|---|---|
| Lab run, 1 L reactor | **12** | result in seconds |
| Pilot batch, 50 L reactor R-201 | **2** | result **90 minutes** after you submit (includes the full batch record) |

Your token and the API address are in `YOUR_TOKEN.txt`.

You can't run plant batches. Budget is consumed when you submit, and it can't be refunded. Invalid requests (out of range, missing fields) are rejected and don't consume budget. Plan your pilot batches early: two pilot batches submitted on Monday at 17:00 will come back too late to use.

The API accepts experiments from **Friday 27 November, 10:00 to Monday 30 November, 18:00 (Paris)**.

## 4. What to submit

Email everything to **Océane** at **oceane.mavros@decaplants.com** with the subject **"Hackathon submission – <your candidate_id>"**, before **Monday 30 November, 18:00 (Paris)**. Send a zip, or a link to a private repo we can access.

1. **`recommendation.json`**: one plant recipe for R-401 (use the template).
2. **`predictions.csv`**: for each of the 10 rows in `holdout_plant_conditions.csv`, your prediction of yield and impurity at plant scale, each with a 90 % prediction interval (use the template).
3. **`memo.pdf` or `memo.md`**: at most one page, written for the tech transfer engineer. It should cover what you recommend, why, how confident you are, what could go wrong at 500 L, and what you'd do next with more budget.
4. **Code**: a repository that reproduces your recommendation and predictions with a single command (`make all`, `python run.py`, or similar), plus a short README. It must run on a normal laptop in under 30 minutes.

## 5. How you're scored

| Part | Weight | How |
|---|---|---|
| Plant result | 35 % | We run your recommended recipe in plant reactor R-401 several times, with normal batch-to-batch raw material variation. It's scored on whether every batch meets **all** constraints, then on cost of goods. A recipe that only works on a good day scores poorly. |
| Predictions | 20 % | The 10 hold-out plant batches. Scored by a proper interval score: being right and honest about uncertainty both count. Intervals that are too narrow are penalised, and so are intervals that are uselessly wide. |
| Use of the experiment budget | 15 % | What you chose to test, and why. We read your experiment log next to your memo. |
| Memo | 15 % | Could the tech transfer engineer act on it tomorrow morning? Is it correct, specific and honest? |
| Code and reproducibility | 15 % | It runs, it's clean, and the reasoning is traceable in the code. |

The **top 10** go on to Round 2: a 45-minute defense of your work with Farhan and our Tech Expert. Expect questions about your choices, your code and your assumptions, plus a change to the problem you'll reason about live. Round 3 is an interview with Varun.

## 6. Rules

- Individual work. Don't share your token, data or results with other candidates.
- Any tools are allowed, including AI assistants. You must be able to explain and defend every line and every number you submit.
- Don't attack, overload or reverse-engineer the API. Rate limit: 30 requests per minute.
- If you're late, **submit anyway** and tell us. Late work is reviewed, with a note on timing. If something important comes up (illness, access problems, an API issue), contact **Océane** (oceane.mavros@decaplants.com, or a Slack DM) straight away.
- Ownership of your work: see `RULES.md`.

Good luck. Think like the person who has to stand next to the reactor on the first plant batch.

— The DecaPlants team

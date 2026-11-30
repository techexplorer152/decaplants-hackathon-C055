# Experiment API

Base URL and your token are in `YOUR_TOKEN.txt`. Every request needs this header:

```
Authorization: Bearer <your token>
```

The API accepts new experiments only during the hackathon window (Fri 27 Nov 10:00 to Mon 30 Nov 18:00, Paris time). After the window closes, reading your results still works. Rate limit: 30 requests per minute.

## Endpoints

### `GET /v1/status`
Shows your remaining budget, the pilot turnaround time, the window and the variable bounds.

### `POST /v1/lab`: run one 1 L lab experiment
```json
{
  "conditions": {"T": 80, "eq_B": 1.10, "solvent": 3.0, "t_dose": 1.0, "cat": 1.0},
  "note": "free text, optional: why you ran this"
}
```
The result comes back immediately:
```json
{
  "id": 17, "scale": "lab", "status": "done",
  "result": {"yield_pct": 97.9, "impurity_pct": 0.161, "unreacted_A_pct": 1.12,
             "T_max": 80.1, "pd_ppm": 4.7, "batch_kg_A": 0.219},
  "budget_remaining": 11
}
```

### `POST /v1/pilot`: run one 50 L pilot batch in R-201
Same body as `/v1/lab`. Returns `"status": "running"` with a `ready_at` time. Results, including a full batch record with a 5-minute temperature log of reactor temperature `T` and jacket temperature `Tj`, are available **90 minutes** later.

### `GET /v1/experiments/{id}`
Check the status or result of one experiment.

### `GET /v1/history`
Lists all your experiments with conditions, notes and results.

## Errors
- `400`: invalid conditions (missing variable or out of range). **No budget is consumed.**
- `401`: missing or wrong token.
- `403`: outside the hackathon window.
- `409`: budget for that scale is exhausted.
- `429`: rate limit.

The `note` you attach to each experiment is part of how we assess your use of the budget. Use it to say what each experiment is meant to find out.

All measurements include realistic analytical noise and batch-to-batch raw material variation. Running the same conditions twice won't give identical numbers.

# CROUS Fast Pass — Cafeteria Queue Simulation

Simulation of the lunch rush at a CROUS university cafeteria (l'Amazone), used to test whether a paid **Fast Pass** improves waiting times and revenue without hurting students who keep the standard pass.

Group project for the *Modeling and Simulation in Python* course, Université de Bordeaux.

## The question

If 25% of students paid €3.50 for a Fast Pass instead of €1, how should the 3 serving counters be split between Fast Pass and standard students? And what does that change for:
- average and worst-case (90th percentile) waiting time for each group
- how many students get served before closing time
- total revenue

## Repository contents

| File | Description |
|---|---|
| `prototype.py` | First deterministic model built with `modsim`. Students arrive at a fixed rate per minute and 3 standard counters serve them. Plots queue length, students served, students still outside and the projected waiting time. |
| `simulation.py` | Main model. A discrete-event, Monte Carlo simulation of individual students that compares the baseline with 3 Fast Pass scenarios over 500 simulated lunch rushes. |

## Model assumptions

| Parameter | Value |
|---|---|
| Service window | 90 min (12:00 – 13:30) |
| Students per day | 1,500 |
| Arrival profile | 26% between 12:00–12:30, 48% between 12:30–13:00 (rush), 26% between 13:00–13:30. Arrivals are uniform within each block. |
| Fast Pass share | 25% of students, assigned at random |
| Service time | Gamma distribution (shape = 4), mean ≈ 10 s per student |
| Prices | Standard €1.00, Fast Pass €3.50 |
| Counters | 3 |
| Repetitions | 500 simulated days (seed = 45, for reproducibility) |

We chose a gamma service time over an exponential one because it gives more realistic service times: few near-zero services, and a bounded spread.

## Scenarios

| Scenario | Counters | Queues |
|---|---|---|
| **Baseline** | 3 shared | One queue, no Fast Pass (everyone pays €1) |
| **S1** | 2 Fast / 1 Standard | Two separate queues, rigid |
| **S2** | 1 Fast / 2 Standard | Two separate queues, rigid |
| **S3** | 2 Fast / 1 Standard, flexible | Fast counters serve standard students whenever the Fast queue is empty |

All scenarios are run on the **same** generated students each day (same arrivals, passes and service times), so the comparison between them is fair.

## Output metrics

For each scenario, averaged over the 500 days:
- `wait fast` / `wait standard` / `wait ALL`: mean waiting time (min)
- `p90 fast` / `p90 std`: 90th percentile waiting time (min)
- `served`: students served before 13:30
- `revenue`: revenue in € from students served before 13:30
- `end (min)`: time when the last student finishes being served

The full results tables and analysis are in the project report (Google Doc).

## How to run

```bash
pip install numpy matplotlib modsim
python simulation.py   # prints the results table
python prototype.py    # shows the prototype plots
```

## Limitations

- Arrivals are uniform within each 30-minute block, so the profile is a step function rather than a smooth curve.
- Every student uses only one counter, with no choice of dish, tray pick-up or cashier step.
- Students never leave the queue (no balking or abandonment), and Fast Pass uptake is fixed at 25% instead of depending on the price.
- The prototype's service rate (4 students/min) underestimates real throughput, because consecutive students overlap at the counter. This was the main reason we moved to the event-based model.

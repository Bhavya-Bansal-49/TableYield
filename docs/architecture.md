# Architecture and assumptions

| Layer | Implementation | Information used |
|---|---|---|
| Simulator | `tableyield/model.py · generate` | Seeded weekday/service patterns, drifting levels, noisy latent demand, capacity and action-response multipliers |
| Forecast | `forecast` | Historical organic seated counts and future calendar/capacity |
| Action score | `options` | Forecast, staffed capacity, unit contribution and fictional action assumptions |
| Allocation | `optimize` | Action value in cents and reserve in whole dollars. States track best plan at each attainable commitment. |
| Explanation | `explain` and `app.py` | Selected action, local alternatives and unallocated weekly spend |
| Evaluation | `python -m tableyield.evaluate` | Rolling weekly decision replay scored against hidden synthetic outcomes with noisy response |

The simulated consumer response is a fixed effect by action and service, modulated by weekday for Boost. It is a scenario model with no treatment-effect training. Holdout scoring replaces forecast organic covers with simulated actual covers and applies independent, noisy response multipliers. This gives the optimizer no access to future outcomes while evaluating under the same structural cost assumptions. Halving realized response probes systematic overestimation while keeping chosen plans fixed.

The optimizer enforces a deterministic commitment cap for these fictional pricing rules. It clips extra covers to forecast headroom for planning and to observed headroom for scoring. Contribution is linear and fixed per incremental cover. Windows are modeled as disjoint blocks with independent capacity. Table mix, party size, cross-window table turns, waitlists, pacing, taxes, and shifting diners between windows or restaurants are outside the simulation. The forecast models seated organic covers, so demand at sold-out services is unidentifiable from covers alone. The demo has point estimates and scenario controls. It does not compute confidence intervals or predict the cost of a live campaign.

Before any live pilot, validate cost and attribution contracts, enforce inventory and budget at booking/settlement time, account for no-shows and cannibalization, and measure action effects using randomization. Use simple models until more complex methods improve out-of-time decision quality. Suppress paid recommendations when inputs are stale or estimated contribution is too uncertain for the operator's risk tolerance.

# TableYield

**Which dining windows should we promote this week, and how much contribution can we expect after paying for it?**

TableYield is an independent, runnable product case study for OpenTable’s Principal Product Manager, Restaurant Product role. A fictional restaurant allocates a weekly promotion budget across 21 service windows. TableYield forecasts organic seated covers, estimates how many additional covers each fictional offer could seat, and chooses a weekly plan that maximizes incremental contribution under capacity and budget limits.

All restaurant data, promotion mechanics, prices, and outcomes are synthetic. Boost and Bonus Points are labels for modeled actions. This project has no affiliation with OpenTable. [Role brief mirror](https://rocketlist.ai/jobs/opentable-principal-product-manager-restaurant-product-8734135002)

## Run the demo

Use Python 3.11. From the repository root:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. The app runs locally without keys or external data.

1. Review the default $400 plan for Juniper Bistro.
2. Inspect a paid window and compare its expected contribution and budget commitment with both alternatives.
3. Reduce the assumed response or staffed capacity and watch the plan change. Set the budget to $0 to return an all-organic plan.

## Reproduce the evaluation

```bash
python -m unittest discover -s tests -v
python -m tableyield.evaluate
```

Seed 42 generates 64 weeks for evaluation. Each of the last 16 weeks is scored using only earlier weeks for forecasting. Organic cover MAE was **3.50 covers per window** versus **4.79** for the previous week's same window. All policies share a $400 weekly cap. Amounts below are weekly averages under the simulator.

| Policy | Incremental contribution | Simulated spend | Extra covers | Budget reserved |
|---|---:|---:|---:|---:|
| No promotion | $0.00 | $0.00 | 0.00 | $0.00 |
| Boost lowest forecast occupancy first | $167.65 | $368.00 | 22.32 | $368.00 |
| TableYield | $482.17 | $248.45 | 30.44 | $360.00 |

These results show behavior under the chosen assumptions. When realized response is cut in half with plans held fixed, weekly contribution falls to $165.66 for TableYield and −$98.15 for the Boost rule. The simulator shares the policy’s cost and response structure, so these comparisons cannot estimate real-world uplift.

## How decisions are made

`generate → forecast → score three actions per window → optimize weekly plan → explain from scores`

- **Forecast.** Estimate unconstrained-by-promotion seated covers from the same weekday and service, weighting the last six occurrences at 65% and available history at 35%. Inputs are historical seated covers, so demand above capacity is censored.
- **Score.** Clip assumed incremental cover demand to remaining capacity. Incremental contribution equals extra seated covers times unit contribution minus campaign cost. Boost uses a fixed fee. Bonus Points charges per seated cover, including organic covers who would qualify under the fictional rules.
- **Allocate.** An exact multiple-choice knapsack chooses one action per window. It constrains maximum cost, reserving full-capacity exposure for Bonus Points, and uses expected spend for contribution. Equal-value plans favor lower commitment.
- **Explain.** The app renders modeled covers, costs, contribution, and budget trade-offs directly from the scored options. Deterministic copy keeps all numbers auditable and avoids requiring an LLM.

See [product strategy and pilot design](docs/product.md) and [architecture and limitations](docs/architecture.md).

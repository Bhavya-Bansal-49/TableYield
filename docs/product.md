# Product brief

## Decision and first user

A GM at a reservation-led, single-location restaurant reviews the coming week before finalizing staffing and campaigns. When demand is soft, they need to decide which service windows warrant paid promotion and whether the resulting diners cover the cost. Occupancy and booking volume alone can reward campaigns that subsidize existing demand.

Start with operators who have recurring slack, stable staffing capacity, and usable point-of-sale data. Introduce a weekly recommendation review in restaurant software once these inputs can be validated. Predictive accuracy matters when it changes a decision. A launch decision depends on incremental seated contribution across the whole restaurant week.

## MVP requirements

| Operator need | Acceptance criterion |
|---|---|
| Stay within operating limits | At most one action per service window. Expected total covers stay within staffed capacity; maximum modeled spend stays within the weekly cap. |
| Make an informed decision | Show organic covers, headroom via capacity and covers, action alternatives, spend, and contribution in the weekly plan or drilldown. |
| Avoid unnecessary promotion | Allow every window to be skipped. With zero budget or zero response, recommend no paid actions. |
| Keep operator control | Start with recommendations and operator approval. Prototype simulates plan changes and stops before campaign activation. |

Defer automatic campaign execution, multi-location allocation, and diner-level targeting. Pair design and restaurant success with GMs to validate the weekly workflow and units. Data science owns forecast calibration and experiment analysis. Engineering owns attribution, booking inventory, and spend enforcement. Finance reconciles fees and incentive liability.

## Pilot and experiment

1. **Shadow mode.** Reconcile all-channel seated covers, check totals and discounts against POS, measure forecast error by window and sellout frequency, and review recommendations with operators. Log model version, inputs as of decision time, competing actions, recommendations, consent, observed exposure, spend, cancellations and completed covers. Missing cost or capacity inputs suppress paid recommendations in the pilot.
2. **Randomized pilot.** Randomize eligible restaurants to existing planning or operator-approved TableYield recommendations. Stratify by market and pre-period volume and contribution. Where shared diner traffic makes spillover material, randomize clusters of neighboring restaurants with enough clusters for power. Keep existing commercial rules and matched maximum spend eligibility across groups. Analyze assignment as intention to treat, including declines.
3. **Primary outcome.** Difference in all-channel weekly restaurant contribution per eligible restaurant, net of promotion and incentive costs. Use POS revenue less variable serving costs and campaign fees, accounting once for each discount. Whole-week measurement captures shifts across services within that week. Inspect adjacent weeks and nearby restaurants for displacement.
4. **Ship gate.** Pre-register the minimum worthwhile effect with operators and finance. Size the test from pre-period variance, cluster correlation, and expected adoption before enrollment. Advance only if the primary confidence interval clears the agreed threshold and guardrails stay within pre-set bounds. Guardrails include budget breach, no-shows, wait times, cannibalization, and diner complaints. Pause for budget enforcement failures. Review results by restaurant segment before broadening eligibility.

The policy test measures recommendation effectiveness as shipped. To estimate separate action effects, run a follow-up randomized three-arm pilot among eligible windows or clusters with explicit exposure assignment and a no-promotion arm. Use those data to calibrate action response and uncertainty before increasing automation.

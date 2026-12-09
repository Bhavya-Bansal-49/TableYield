"""Rolling holdout with hidden outcomes and matched weekly commitments."""
from collections import defaultdict
from statistics import mean

from tableyield.model import ACTIONS, forecast, generate, optimize, options


def evaluate(seed=42, budget=400, realized_strength=1):
    slots = generate(seed)
    results = defaultdict(list)
    errors, naive_errors = [], []
    for start in range(48 * 21, len(slots), 21):
        history, week = slots[:start], slots[start:start + 21]
        organic = forecast(history, week)
        rows = [options(slot, predicted) for slot, predicted in zip(week, organic)]
        manual = [row[0] for row in rows]
        remaining = budget
        # Common rule: buy Boost for the lowest forecast occupancy first.
        for i in sorted(range(len(week)), key=lambda i: organic[i] / week[i].capacity):
            if rows[i][1].reserve <= remaining:
                manual[i] = rows[i][1]
                remaining -= manual[i].reserve
        for i, slot in enumerate(week):
            errors.append(abs(organic[i] - slot.seated))
            naive_errors.append(abs(history[-21 + i].seated - slot.seated))
        outcomes = [options(slot, slot.seated, strength=realized_strength, realized=True) for slot in week]
        plans = {
            "No promotion": [row[0] for row in rows],
            "Lowest occupancy / Boost": manual,
            "TableYield": optimize(rows, budget),
        }
        for name, plan in plans.items():
            realized = [row[ACTIONS.index(choice.action)] for row, choice in zip(outcomes, plan)]
            results[name].append((
                sum(item.net for item in realized), sum(item.spend for item in realized),
                sum(item.extra for item in realized), sum(item.reserve for item in plan),
            ))
    return mean(errors), mean(naive_errors), results


def main():
    error, naive, results = evaluate()
    print(f"Rolling holdout | 16 weeks | seed 42 | $400 weekly cap")
    print(f"Organic cover MAE: {error:.2f} vs {naive:.2f} last-week baseline")
    print_results(results)
    print("\nStress test | same plans and cap, half the realized response")
    print_results(evaluate(realized_strength=0.5)[2])


def print_results(results):
    for name, weeks in results.items():
        net, spend, covers, reserved = map(mean, zip(*weeks))
        losses = sum(week[0] < 0 for week in weeks)
        print(f"{name:26} net ${net:7.2f}  spend ${spend:6.2f}  "
              f"covers {covers:5.2f}  reserved ${reserved:6.2f}  loss weeks {losses}")


if __name__ == "__main__":
    main()

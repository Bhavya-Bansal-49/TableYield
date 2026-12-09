"""Seeded restaurant simulation, forecast, and weekly promotion policy."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random
from statistics import mean

ACTIONS = ("No action", "Boost", "Bonus Points")
SERVICES = ("Early dinner", "Prime dinner", "Late dinner")


@dataclass(frozen=True)
class Slot:
    day: date
    service: str
    capacity: int
    demand: int           # Simulator-only latent organic requests
    seated: int           # Observable organic covers
    response: tuple       # Simulator-only realized response multipliers

    @property
    def label(self):
        return f"{self.day:%a %b %d} · {self.service}"


def generate(seed=42, weeks=64):
    """Generate Monday-start weeks with season shifts and independent noise."""
    rng = Random(seed)
    start = date(2025, 1, 6)
    slots = []
    for offset in range(weeks * 7):
        day = start + timedelta(days=offset)
        weekday = day.weekday()
        week = offset // 7
        for service, capacity, base in zip(SERVICES, (28, 40, 24), (15, 30, 12)):
            drift = (week // 8) % 3 - 1
            level = base + (8 if weekday in (4, 5) else -3 if weekday < 2 else 0)
            demand = max(0, round(rng.gauss(level + 2 * drift, 4)))
            response = tuple(max(0, rng.gauss(center, 0.27))
                             for center in (0.90, 0.92))
            slots.append(Slot(day, service, capacity, demand, min(capacity, demand), response))
    return slots


def forecast(history, upcoming):
    """Blend recent weekday/service averages with longer history."""
    groups = defaultdict(list)
    for row in history:
        groups[row.day.weekday(), row.service].append(row.seated)
    estimates = []
    for row in upcoming:
        values = groups[row.day.weekday(), row.service]
        estimate = 0.65 * mean(values[-6:]) + 0.35 * mean(values) if values else 0
        estimates.append(min(row.capacity, round(estimate, 1)))
    return estimates


@dataclass(frozen=True)
class Option:
    action: str
    extra: float
    spend: float
    reserve: int
    net: float


def options(slot, organic, margin=24, strength=1, capacity=None, realized=False):
    """Price all actions using explicit fictional exposure and cost assumptions."""
    capacity = slot.capacity if capacity is None else capacity
    organic = min(organic, capacity)
    headroom = capacity - organic
    early = slot.service == SERVICES[0]
    # Bonus Points can charge on covers who would have come organically.
    boost_lift = (8 if early else 6) * (0.75 if slot.day.weekday() in (4, 5) else 1)
    points_lift = 5 if early else 7
    boost_factor, points_factor = slot.response if realized else (1, 1)
    boost = min(headroom, boost_lift * strength * boost_factor)
    points = min(headroom, points_lift * strength * points_factor)
    points_spend = 3 * (organic + points)
    return (
        Option(ACTIONS[0], 0, 0, 0, 0),
        Option(ACTIONS[1], boost, 92, 92, round(boost * margin - 92, 2)),
        Option(ACTIONS[2], points, points_spend, 3 * capacity, round(points * margin - points_spend, 2)),
    )


def optimize(rows, budget):
    """Exact multiple-choice knapsack. Ties favor lower committed spend."""
    states = {0: (0, ())}
    for row in rows:
        next_states = {}
        for used, (value, plan) in states.items():
            for option in row:
                total = used + option.reserve
                score = value + round(option.net * 100)
                if total <= budget and (total not in next_states or score > next_states[total][0]):
                    next_states[total] = (score, plan + (option,))
        states = next_states
    return max(states.items(), key=lambda item: (item[1][0], -item[0]))[1][1]


def explain(row, selected, remaining):
    best = max(row, key=lambda item: item.net)
    if selected.action == ACTIONS[0]:
        if best.net <= 0:
            return "No paid action has positive modeled contribution for this window."
        return f"Positive options exceed the ${remaining:,} unallocated budget. The plan commits spend to other windows."
    detail = (
        f"{selected.action} adds {selected.extra:.1f} modeled seated covers after capacity "
        f"limits, at ${selected.spend:,.0f} expected spend and "
        f"${selected.net:,.0f} incremental contribution. It reserves ${selected.reserve:,}."
    )
    if selected.net < best.net:
        detail += f" {best.action} has higher standalone value but uses more of the weekly budget."
    return detail

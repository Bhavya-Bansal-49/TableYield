import streamlit as st

from tableyield.model import explain, forecast, generate, optimize, options

st.set_page_config(page_title="TableYield", page_icon="🍽️", layout="wide")


@st.cache_data
def scenario():
    data = generate(weeks=65)
    week = data[-21:]
    return week, forecast(data[:-21], week)


st.title("TableYield")
st.write("Plan a week of promotions around the covers you expect to seat anyway.")
st.caption("Juniper Bistro · Fictional restaurant · All demand, costs, and promotion responses are simulated")
with st.sidebar:
    st.header("Planning assumptions")
    budget = st.slider("Weekly commitment limit ($)", 0, 1000, 400, 25)
    margin = st.slider("Contribution per extra seated cover ($)", 5, 60, 24)
    capacity_pct = st.slider("Staffed capacity (% of normal)", 50, 100, 100, 5)
    strength = st.slider("Assumed promotion response (%)", 0, 150, 100, 5)
    st.caption("Boost costs $92 per selected window. Bonus Points costs $3 per seated cover "
               "and reserves enough for a full window.")

week, predictions = scenario()
st.subheader(f"Service plan · {week[0].day:%b %d}–{week[-1].day:%b %d, %Y}")
capacities = [slot.capacity * capacity_pct // 100 for slot in week]
organic = [min(prediction, cap) for prediction, cap in zip(predictions, capacities)]
rows = [options(slot, prediction, margin, strength / 100, cap)
        for slot, prediction, cap in zip(week, organic, capacities)]
plan = optimize(rows, budget)
reserved = sum(choice.reserve for choice in plan)
net = sum(choice.net for choice in plan)
extra = sum(choice.extra for choice in plan)
spend = sum(choice.spend for choice in plan)
for col, label, value in zip(st.columns(4),
                            ("Incremental contribution", "Extra seated covers", "Expected spend", "Budget reserved"),
                            (f"${net:,.0f}", f"{extra:.1f}", f"${spend:,.0f}", f"${reserved:,} / ${budget:,}")):
    col.metric(label, value)

st.dataframe([
    {"Service window": slot.label, "Organic covers": round(base, 1), "Capacity": cap,
     "Recommendation": choice.action, "Extra covers": round(choice.extra, 1),
     "Expected spend ($)": round(choice.spend, 2), "Reserved ($)": choice.reserve,
     "Net contribution ($)": choice.net}
    for slot, base, cap, choice in zip(week, organic, capacities, plan)
], hide_index=True, height=425)

st.subheader("Inspect a recommendation")
first_paid = next((i for i, choice in enumerate(plan) if choice.reserve), 0)
selected = st.selectbox("Service window", range(len(week)), index=first_paid,
                        format_func=lambda index: week[index].label)
st.write(explain(rows[selected], plan[selected], budget - reserved))
st.dataframe([
    {"Action": option.action, "Extra covers": round(option.extra, 1),
     "Expected spend ($)": round(option.spend, 2), "Reserved ($)": option.reserve,
     "Net contribution ($)": option.net}
    for option in rows[selected]
], hide_index=True)
st.caption("Scenario estimates only. Changing the assumptions recalculates the entire plan. "
           "No campaigns are launched from this demo.")

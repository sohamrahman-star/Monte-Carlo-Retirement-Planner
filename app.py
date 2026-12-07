import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from monte_carlo import RetirementInputs, run_simulation

st.set_page_config(
    page_title="Monte Carlo Retirement Planner",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Monte Carlo Retirement Planner")

st.caption(
    "Retirement forecasting, portfolio risk modeling, "
    "and financial scenario analysis."
)

# Financial input sidebar

st.sidebar.header("Financial Assumptions")

with st.sidebar:

    st.subheader("Personal Information")

    current_age = st.number_input(
        "Current Age", 18, 80, 30
    )

    retirement_age = st.number_input(
        "Retirement Age", 19, 90, 65
    )

    life_expectancy = st.number_input(
        "Life Expectancy", 50, 110, 95
    )

    st.divider()

    st.subheader("Financial Information")

    current_portfolio = st.number_input(
        "Current Portfolio ($)",
        min_value=0,
        value=100000,
        step=10000
    )

    annual_contribution = st.number_input(
        "Annual Contribution ($)",
        min_value=0,
        value=15000,
        step=1000
    )

    contribution_growth = st.slider(
        "Annual Contribution Growth (%)",
        0.0, 10.0, 3.0, 0.5
    )

    annual_spending = st.number_input(
        "Annual Retirement Spending ($)",
        min_value=0,
        value=80000,
        step=5000
    )

    annual_retirement_income = st.number_input(
        "Annual Retirement Income ($)",
        min_value=0,
        value=24000,
        step=1000,
        help="Social Security, pensions, and other retirement income."
    )

    st.divider()

    st.subheader("Portfolio Assumptions")

    stock_allocation = st.slider(
        "Stock Allocation (%)",
        0, 100, 80, 5
    )

    bond_allocation = 100 - stock_allocation

    st.caption(f"Bond Allocation: {bond_allocation}%")

    stock_return = st.slider(
        "Expected Stock Return (%)",
        0.0, 15.0, 8.0, 0.5
    )

    stock_volatility = st.slider(
        "Stock Volatility (%)",
        0.0, 40.0, 18.0, 0.5
    )

    bond_return = st.slider(
        "Expected Bond Return (%)",
        0.0, 10.0, 4.0, 0.5
    )

    bond_volatility = st.slider(
        "Bond Volatility (%)",
        0.0, 20.0, 6.0, 0.5
    )

    stock_bond_correlation = st.slider(
        "Stock-Bond Correlation",
        -1.0, 1.0, 0.10, 0.05
    )

    st.divider()

    st.subheader("Economic Assumptions")

    inflation = st.slider(
        "Annual Inflation (%)",
        0.0, 10.0, 2.5, 0.1
    )

    management_fee = st.slider(
        "Annual Management Fee (%)",
        0.0, 3.0, 0.5, 0.1
    )

    st.divider()

    st.subheader("Simulation Settings")

    num_simulations = st.selectbox(
        "Number of Simulations",
        [1000, 5000, 10000, 25000],
        index=2
    )

    run_button = st.button(
        "Run Simulation",
        type="primary",
     width="stretch"
    )

st.divider()

# Capture current assumptions

assumptions = dict(
    current_age=current_age,
    retirement_age=retirement_age,
    life_expectancy=life_expectancy,
    initial_portfolio=current_portfolio,
    annual_contribution=annual_contribution,
    contribution_growth=contribution_growth / 100,
    annual_retirement_spending=annual_spending,
    annual_retirement_income=annual_retirement_income,
    stock_allocation=stock_allocation / 100,
    stock_return=stock_return / 100,
    stock_volatility=stock_volatility / 100,
    bond_return=bond_return / 100,
    bond_volatility=bond_volatility / 100,
    stock_bond_correlation=stock_bond_correlation,
    inflation_rate=inflation / 100,
    annual_fee=management_fee / 100,
    num_simulations=num_simulations
)

# Connect Monte Carlo engine

if run_button:

    if not current_age < retirement_age < life_expectancy:
        st.error(
            "Current age must be below retirement age, "
            "and retirement age must be below life expectancy."
        )
        st.stop()

    inputs = RetirementInputs(**assumptions)

    with st.spinner("Running Monte Carlo simulations..."):
        results = run_simulation(inputs, seed=42)

    st.session_state["results"] = results
    st.session_state["simulation_inputs"] = inputs
    st.session_state["last_assumptions"] = assumptions

# Display simulation results

if "results" in st.session_state:

    results = st.session_state["results"]
    saved_inputs = st.session_state["simulation_inputs"]

    if st.session_state.get("last_assumptions") != assumptions:
        st.warning(
            "Financial assumptions have changed. "
            "Run the simulation again to update your results."
        )

    st.subheader("Retirement Outlook")

    success_rate = results["success_rate"]
    failure_rate = results["failure_rate"]

    median_retirement = results["median_retirement_balance"]
    median_ending = results["median_ending_balance"]

    successful = results["successful_simulations"]
    failed = results["failed_simulations"]

    total_simulations = successful + failed

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Probability of Success",
        f"{success_rate:.1f}%"
    )

    col2.metric(
        "Probability of Failure",
        f"{failure_rate:.1f}%"
    )

    col3.metric(
        "Median Portfolio at Retirement",
        f"${median_retirement:,.0f}"
    )

    col4.metric(
        "Median Ending Portfolio",
        f"${median_ending:,.0f}"
    )

    st.divider()

    # Portfolio projection chart

    st.subheader("Portfolio Value Projections")

    dollar_view = st.radio(
        "Dollar Value",
        ["Nominal Dollars", "Today's Dollars"],
        horizontal=True
    )

    projections = results["percentiles"].copy()

    if dollar_view == "Today's Dollars":

        years = projections["Age"] - saved_inputs.current_age

        inflation_factor = (
            1 + saved_inputs.inflation_rate
        ) ** years

        for column in ["P10", "P25", "P50", "P75", "P90"]:
            projections[column] = (
                projections[column] / inflation_factor
            )

    fig = go.Figure()

    # 90th percentile

    fig.add_trace(go.Scatter(
        x=projections["Age"],
        y=projections["P90"],
        name="90th Percentile",
        mode="lines",
        line=dict(color="#94A3B8", width=1.5),
        hovertemplate="Age %{x}<br>$%{y:,.0f}<extra>90th Percentile</extra>"
    ))

    # 10th percentile and outer probability band

    fig.add_trace(go.Scatter(
        x=projections["Age"],
        y=projections["P10"],
        name="10th Percentile",
        mode="lines",
        line=dict(color="#94A3B8", width=1.5),
        fill="tonexty",
        fillcolor="rgba(148,163,184,0.15)",
        hovertemplate="Age %{x}<br>$%{y:,.0f}<extra>10th Percentile</extra>"
    ))

    # 75th percentile

    fig.add_trace(go.Scatter(
        x=projections["Age"],
        y=projections["P75"],
        name="75th Percentile",
        mode="lines",
        line=dict(color="#60A5FA", width=1.5),
        hovertemplate="Age %{x}<br>$%{y:,.0f}<extra>75th Percentile</extra>"
    ))

    # 25th percentile and inner probability band

    fig.add_trace(go.Scatter(
        x=projections["Age"],
        y=projections["P25"],
        name="25th Percentile",
        mode="lines",
        line=dict(color="#60A5FA", width=1.5),
        fill="tonexty",
        fillcolor="rgba(59,130,246,0.18)",
        hovertemplate="Age %{x}<br>$%{y:,.0f}<extra>25th Percentile</extra>"
    ))

    # Median projection

    fig.add_trace(go.Scatter(
        x=projections["Age"],
        y=projections["P50"],
        name="50th Percentile (Median)",
        mode="lines",
        line=dict(color="#2563EB", width=3),
        hovertemplate="Age %{x}<br>$%{y:,.0f}<extra>Median</extra>"
    ))

    # Retirement age marker

    fig.add_vline(
        x=saved_inputs.retirement_age,
        line_dash="dash",
        line_color="#64748B",
        annotation_text="Retirement",
        annotation_position="top right"
    )

    fig.update_layout(
        height=500,
        xaxis_title="Age",
        yaxis_title=f"Portfolio Value ({dollar_view})",
        yaxis_tickprefix="$",
        yaxis_tickformat=",.0f",
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="center",
            x=0.5
        ),
        margin=dict(l=20, r=20, t=30, b=80)
    )

    st.plotly_chart(
        fig,
     width="stretch"
    )

    st.caption(
        "Percentiles represent the distribution of portfolio "
        "values at each age, rather than individual simulation paths. "
        "The shaded areas show the middle 50% and 80% of outcomes."
    )

    st.caption(
        "The dollar-value toggle applies to the chart only. "
        "Summary metrics remain in nominal dollars."
    )

    st.divider()
    st.subheader("Scenario Analysis")

    if st.button("Compare Scenarios"):

        baseline = st.session_state["last_assumptions"]

        scenarios = {
            "Baseline": {},
            "Retire 5 Years Later": {
                "retirement_age": baseline["retirement_age"] + 5
            },
            "Increase Contributions by 20%": {
                "annual_contribution":
                    baseline["annual_contribution"] * 1.20
            },
            "Reduce Spending by 10%": {
                "annual_retirement_spending":
                    baseline["annual_retirement_spending"] * 0.90
            },
            "Lower Stock Returns by 2 Percentage Points": {
                "stock_return": baseline["stock_return"] - 0.02
            }
        }

        comparison = []

        with st.spinner("Analyzing scenarios..."):

            for name, changes in scenarios.items():

                modified = {**baseline, **changes}

                if modified["retirement_age"] >= modified["life_expectancy"]:
                    continue

                scenario_inputs = RetirementInputs(**modified)

                outcome = run_simulation(
                    scenario_inputs, seed=42
                )

                comparison.append({
                    "Scenario": name,
                    "Success Rate (%)": outcome["success_rate"],
                    "Change (pp)": outcome["success_rate"] - success_rate,
                    "Median Ending Portfolio":
                        outcome["median_ending_balance"]
                })

        st.session_state["scenario_comparison"] = {
            "baseline": baseline.copy(),
            "data": pd.DataFrame(comparison)
        }

    comparison = st.session_state.get("scenario_comparison")

    if comparison and comparison["baseline"] == st.session_state["last_assumptions"]:

        scenario_df = comparison["data"]

        st.dataframe(
            scenario_df.style.format({
                "Success Rate (%)": "{:.1f}%",
                "Change (pp)": "{:+.1f}",
                "Median Ending Portfolio": "${:,.0f}"
            }),
            hide_index=True,
         width="stretch"
        )

        scenario_fig = go.Figure(go.Bar(
            x=scenario_df["Success Rate (%)"],
            y=scenario_df["Scenario"],
            orientation="h",
            marker_color=[
                "#64748B" if name == "Baseline"
                else "#16A34A" if change > 0
                else "#DC2626" if change < 0
                else "#64748B"
                for name, change in zip(
                    scenario_df["Scenario"],
                    scenario_df["Change (pp)"]
                )
            ],
            text=scenario_df["Success Rate (%)"].map(
                lambda x: f"{x:.1f}%"
            ),
            textposition="auto"
        ))

        scenario_fig.update_layout(
            height=350,
            xaxis=dict(
                title="Probability of Success",
                range=[0, 100],
                ticksuffix="%"
            ),
            yaxis=dict(autorange="reversed"),
            margin=dict(l=10, r=20, t=20, b=20)
        )

        st.plotly_chart(
            scenario_fig,
         width="stretch"
        )

    st.divider()
    # Simulation outcomes

    st.subheader("Simulation Outcomes")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Simulations",
        f"{total_simulations:,}"
    )

    col2.metric(
        "Successful Simulations",
        f"{successful:,}"
    )

    col3.metric(
        "Failed Simulations",
        f"{failed:,}"
    )

    st.progress(
        float(np.clip(success_rate / 100, 0, 1)),
        text=f"{success_rate:.1f}% Probability of Success"
    )

    st.caption(
        "Success rates represent modeled outcomes under "
        "the selected assumptions, not guaranteed future results."
    )

else:

    st.info(
        "Configure your financial assumptions "
        "and run the simulation."
    )
st.divider()

st.caption(
    "Monte Carlo Retirement Planner | Version 1.0 | "
    "Developed by Soham Rahman"
)

st.caption(
    "For educational and illustrative purposes only. "
    "This model does not account for taxes or "
    "account-specific withdrawal rules."
)
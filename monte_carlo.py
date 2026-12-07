import numpy as np
import pandas as pd
from dataclasses import dataclass


@dataclass
class RetirementInputs:
    current_age: int = 30
    retirement_age: int = 65
    life_expectancy: int = 95

    initial_portfolio: float = 100000
    annual_contribution: float = 15000
    contribution_growth: float = 0.02

    annual_retirement_spending: float = 60000
    annual_retirement_income: float = 24000

    stock_allocation: float = 0.70
    stock_return: float = 0.08
    stock_volatility: float = 0.18

    bond_return: float = 0.04
    bond_volatility: float = 0.06

    stock_bond_correlation: float = 0.10
    inflation_rate: float = 0.025
    annual_fee: float = 0.005

    num_simulations: int = 10000


def generate_returns(inputs, seed=None):
    rng = np.random.default_rng(seed)

    years = inputs.life_expectancy - inputs.current_age

    means = [
        inputs.stock_return,
        inputs.bond_return
    ]

    covariance = (
        inputs.stock_bond_correlation
        * inputs.stock_volatility
        * inputs.bond_volatility
    )

    cov_matrix = [
        [inputs.stock_volatility ** 2, covariance],
        [covariance, inputs.bond_volatility ** 2]
    ]

    asset_returns = rng.multivariate_normal(
        mean=means,
        cov=cov_matrix,
        size=(inputs.num_simulations, years)
    )

    stock_returns = np.maximum(asset_returns[:, :, 0], -1)
    bond_returns = np.maximum(asset_returns[:, :, 1], -1)

    portfolio_returns = (
        inputs.stock_allocation * stock_returns
        + (1 - inputs.stock_allocation) * bond_returns
    )

    net_returns = (
        (1 + portfolio_returns)
        * (1 - inputs.annual_fee)
        - 1
    )

    return net_returns


def simulate_accumulation(inputs, returns):
    years = inputs.retirement_age - inputs.current_age

    balances = np.zeros(
        (inputs.num_simulations, years + 1)
    )

    balances[:, 0] = inputs.initial_portfolio

    contribution = inputs.annual_contribution

    for year in range(years):
        balances[:, year + 1] = (
            balances[:, year] * (1 + returns[:, year])
            + contribution
        )

        contribution *= (1 + inputs.contribution_growth)

    return balances


def simulate_distribution(inputs, returns, accumulation):
    accumulation_years = (
        inputs.retirement_age - inputs.current_age
    )

    retirement_years = (
        inputs.life_expectancy - inputs.retirement_age
    )

    balances = np.zeros(
        (inputs.num_simulations, retirement_years + 1)
    )

    balances[:, 0] = accumulation[:, -1]

    failed = np.zeros(
        inputs.num_simulations, dtype=bool
    )

    for year in range(retirement_years):
        total_year = accumulation_years + year

        inflation_factor = (
            (1 + inputs.inflation_rate) ** total_year
        )

        spending = (
            inputs.annual_retirement_spending
            * inflation_factor
        )

        income = (
            inputs.annual_retirement_income
            * inflation_factor
        )

        withdrawal = max(spending - income, 0)

        failed |= balances[:, year] < withdrawal

        remaining = np.maximum(
            balances[:, year] - withdrawal, 0
        )

        balances[:, year + 1] = (
            remaining * (1 + returns[:, total_year])
        )

    return balances, failed


def validate_inputs(inputs):
    if not 0 <= inputs.current_age <= inputs.retirement_age < inputs.life_expectancy <= 120:
        raise ValueError("Invalid age assumptions.")

    for name, value in vars(inputs).items():
        if not np.isfinite(value):
            raise ValueError(f"{name} must be finite.")

    for name in [
        "initial_portfolio",
        "annual_contribution",
        "annual_retirement_spending",
        "annual_retirement_income",
        "stock_volatility",
        "bond_volatility"
    ]:
        if getattr(inputs, name) < 0:
            raise ValueError(f"{name} cannot be negative.")

    if not 0 <= inputs.stock_allocation <= 1:
        raise ValueError("Stock allocation must be between 0 and 1.")

    if not -1 <= inputs.stock_bond_correlation <= 1:
        raise ValueError("Correlation must be between -1 and 1.")

    if not 0 <= inputs.annual_fee < 1:
        raise ValueError("Invalid annual fee.")

    for name in [
        "stock_return",
        "bond_return",
        "inflation_rate",
        "contribution_growth"
    ]:
        if getattr(inputs, name) <= -1:
            raise ValueError(f"{name} must exceed -100%.")

    for name in [
        "current_age",
        "retirement_age",
        "life_expectancy",
        "num_simulations"
    ]:
        if not isinstance(getattr(inputs, name), (int, np.integer)):
            raise ValueError(f"{name} must be an integer.")

    if not 1 <= inputs.num_simulations <= 100000:
        raise ValueError("Invalid number of simulations.")


def run_simulation(inputs, seed=None):
    validate_inputs(inputs)
    returns = generate_returns(inputs, seed)

    accumulation = simulate_accumulation(
        inputs, returns
    )

    distribution, failed = simulate_distribution(
        inputs, returns, accumulation
    )

    full_balances = np.concatenate(
        [accumulation, distribution[:, 1:]],
        axis=1
    )

    ages = np.arange(
        inputs.current_age,
        inputs.life_expectancy + 1
    )

    percentiles = pd.DataFrame({
        "Age": ages,
        "P10": np.percentile(full_balances, 10, axis=0),
        "P25": np.percentile(full_balances, 25, axis=0),
        "P50": np.percentile(full_balances, 50, axis=0),
        "P75": np.percentile(full_balances, 75, axis=0),
        "P90": np.percentile(full_balances, 90, axis=0)
    })

    results = {
        "success_rate": float(np.mean(~failed) * 100),
        "failure_rate": float(np.mean(failed) * 100),
        "successful_simulations": int((~failed).sum()),
        "failed_simulations": int(failed.sum()),
        "median_retirement_balance": float(
            np.median(accumulation[:, -1])
        ),
        "median_ending_balance": float(
            np.median(full_balances[:, -1])
        ),
        "percentiles": percentiles,
        "balances": full_balances
    }

    return results
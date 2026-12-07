import numpy as np
from monte_carlo import RetirementInputs, run_simulation


def test_engine():
    base = run_simulation(RetirementInputs(), seed=42)

    # Test 1: Simulation dimensions
    assert base["balances"].shape == (10000, 66)
    print("PASS: Simulation dimensions")

    # Test 2: Success and failure rates
    assert np.isclose(
        base["success_rate"] + base["failure_rate"], 100
    )
    print("PASS: Probability calculations")

    # Test 3: No negative portfolio balances
    assert np.all(base["balances"] >= 0)
    print("PASS: Portfolio balances")

    # Test 4: Higher contributions
    higher_savings = run_simulation(
        RetirementInputs(annual_contribution=30000),
        seed=42
    )

    assert higher_savings["success_rate"] > base["success_rate"]
    print("PASS: Higher contributions improve outcomes")

    # Test 5: Higher retirement spending
    higher_spending = run_simulation(
        RetirementInputs(annual_retirement_spending=100000),
        seed=42
    )

    assert higher_spending["success_rate"] < base["success_rate"]
    print("PASS: Higher spending reduces success")

    # Test 6: No required withdrawals
    no_withdrawals = run_simulation(
        RetirementInputs(annual_retirement_spending=0),
        seed=42
    )

    assert no_withdrawals["success_rate"] == 100
    print("PASS: No required withdrawals")

    # Test 7: Deterministic financial calculation
    deterministic = run_simulation(
        RetirementInputs(
            current_age=30,
            retirement_age=31,
            life_expectancy=32,
            initial_portfolio=100000,
            annual_contribution=10000,
            annual_retirement_spending=20000,
            annual_retirement_income=0,
            stock_return=0,
            bond_return=0,
            stock_volatility=0,
            bond_volatility=0,
            inflation_rate=0,
            annual_fee=0
        ),
        seed=42
    )

    assert np.allclose(
        deterministic["balances"],
        [100000, 110000, 90000]
    )
    print("PASS: Financial calculation accuracy")

    print("\nAll 7 tests passed successfully!")


if __name__ == "__main__":
    test_engine()
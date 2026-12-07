# Monte Carlo Retirement Planner

## Live Application

[Launch the Monte Carlo Retirement Planner](https://monte-carlo-retirement-planner.streamlit.app)

An interactive Python-based financial planning application that evaluates retirement readiness using Monte Carlo simulations.

## Project Overview

The Monte Carlo Retirement Planner models uncertainty in investment returns to evaluate potential retirement outcomes under customizable financial assumptions.

The application provides a probabilistic approach to retirement planning rather than relying solely on deterministic return projections.

## Key Features

- Monte Carlo retirement simulations
- Customizable financial assumptions
- Investment return and volatility modeling
- Retirement probability of success
- Portfolio outcome visualization
- Scenario analysis
- Interactive financial planning dashboard
- Automated model validation tests

## Technology Stack

- Python
- NumPy
- Pandas
- Streamlit
- Plotly
- Pytest
- Git and GitHub

## Project Structure

- `app.py` - Interactive Streamlit application
- `monte_carlo.py` - Financial simulation engine
- `test_monte_carlo.py` - Automated validation tests
- `requirements.txt` - Application dependencies
- `.streamlit/config.toml` - Interface configuration

## Running the Application Locally

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Launch the application:

```bash
python -m streamlit run app.py
```

## Testing and Validation

Install the testing dependency:

```bash
pip install pytest
```

Run the automated test suite:

```bash
python -m pytest -v
```

## Model Limitations

Version 1.0 uses simplified financial assumptions and does not incorporate detailed tax calculations, account-specific withdrawal rules, or comprehensive Social Security benefit calculations.

Simulation results are dependent on user-selected assumptions and do not guarantee future investment performance.

## Future Development

- Tax-aware retirement projections
- Account-specific withdrawal strategies
- Detailed Social Security modeling
- Expanded scenario comparison capabilities
- Additional financial planning functionality

## Disclaimer

This application is intended for educational and illustrative purposes only and does not constitute financial or investment advice.

## Author

Soham Rahman

University of Florida

## Version

Version 1.0

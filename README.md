# Namma Yatri — Product Analytics & Experimentation Lab

This is a deployment-ready portfolio project demonstrating marketplace product analytics with **synthetic data only**. It is not affiliated with, nor based on, Namma Yatri operational or customer data.

## Run locally

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
streamlit run app.py
```

The application automatically creates `data/namma_yatri_synthetic.sqlite` from a fixed random seed. Deploy on Streamlit Community Cloud by selecting this repository and `app.py`; no database credentials, APIs, or paid services are needed.

## Architecture and methodology

`analytics/core.py` creates relational SQLite tables and provides SQL-backed metrics. Streamlit pages render overview, funnel, cohorts/retention, experimentation, growth, data quality, and product insights. The model includes peak demand, driver rejection/non-fulfilment, reassignment, cancellation, repeat behavior, and an intentionally mixed simulated treatment effect. It does not establish real-world causality.

SQL Server adaptation: replace SQLite `strftime`/`date` calls with `DATEPART`, `CAST`, `DATETRUNC`, and `DATEADD`; window-function logic is portable.

## Limitations

The data is generated, customer-level randomization can have marketplace interference, and dashboard claims must be validated against real consented instrumentation before a product rollout.

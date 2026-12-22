# VANTEX — practice prototype

A Flask account and practice-round prototype. It is **not** a real-money trading,
binary-options, gambling, brokerage, or payment platform. Practice results are
random simulations and do not use live market prices.

## Run locally
1. `python -m venv .venv`
2. Activate the environment.
3. `pip install -r requirements.txt`
4. `python app.py`
5. Open http://127.0.0.1:5000

## Before any public launch
Set a strong `SECRET_KEY`, use persistent managed PostgreSQL rather than an
ephemeral local SQLite file, add CSRF protection, rate limits, secure cookie
settings, monitoring, backups, security review, and legal/regulatory approvals.
Do not accept deposits, wagers, or withdrawals with this prototype.

# nlkart-utils — Utility Scripts

## Overview
Standalone Python scripts for business operations: rating calculation, offer matching, and notification sending. Can be run via CLI, batch files, or triggered from the Admin Dashboard API.

## Tech Stack
- Python 3.11, pyodbc (SQL Server direct queries — NOT SQLAlchemy)
- Standalone scripts (no Flask, no web framework)

## Scripts
- `rating_algorithm.py` — Bayesian weighted rating: WR = (v/(v+m))*R + (m/(v+m))*C
- `offer_algorithm.py` — Matches products against OfferRules by category, season, price range, date
- `notification_service.py` — Scans for product approved/rejected events and low stock (<10), creates DB notifications
- `run_all.py` — Runs all three scripts sequentially
- `config.py` — Shared DB connection config

## Conventions
- Each script has a `main()` function returning a JSON-serializable dict
- Scripts connect to DB via `config.py` (same connection string as nlkart-api)
- Batch files in `batch/` for Windows Task Scheduler integration
- Output format: `{ "products_updated": N, ... }` (JSON results)

## Do's and Don'ts
- ALWAYS use pyodbc with raw SQL — NOT SQLAlchemy (unlike nlkart-api)
- ALWAYS return JSON-serializable dicts from main() — the API endpoint serializes these
- NEVER import from nlkart-api — these scripts are fully independent

## Dependency: nlkart-database (SQL Schema)
- Tables used: Products, ProductReviews (rating), OfferRules (offers), Notifications (notifications)
- Connection: Same SQL Server localhost with Windows Auth
- Column names are PascalCase (ProductId, CategoryId, etc.)

## Triggered By
- CLI: `python rating_algorithm.py` (direct execution)
- Batch: `batch/run_all.bat` (Windows Task Scheduler)
- API: nlkart-api `/api/admin/utils/run-rating` endpoint calls these via subprocess

## Related Repos
- nlkart-api (triggers these via /admin/utils/ endpoints): `../nlkart-api`
- nlkart-database (schema these scripts operate on): `../nlkart-database`

---
name: run-utils
description: Run nlkart utility scripts (rating, offers, notifications)
argument-hint: <rating|offers|notifications|all>
user-invocable: true
allowed-tools: Bash, Read
---

# Run Utility Scripts

Run nlkart business utility scripts based on the argument provided.

## Available Scripts

| Argument | Script | What it does |
|----------|--------|-------------|
| `rating` | `rating_algorithm.py` | Recalculate Bayesian weighted ratings for all products |
| `offers` | `offer_algorithm.py` | Match products against OfferRules for discounts |
| `notifications` | `notification_service.py` | Send notifications for approvals, rejections, low stock |
| `all` | `run_all.py` | Run all three scripts sequentially |

## Steps

1. **Determine** which script to run from `$ARGUMENTS` (default: `all`).

2. **Run** the corresponding script:
   - `rating` → `python rating_algorithm.py`
   - `offers` → `python offer_algorithm.py`
   - `notifications` → `python notification_service.py`
   - `all` → `python run_all.py`

3. **Display** the JSON results in a formatted table.

4. **Report** any errors with suggested fixes:
   - Connection error → check SQL Server is running
   - Table not found → run `/deploy-db` in nlkart-database first
   - Permission error → check Windows Auth configuration

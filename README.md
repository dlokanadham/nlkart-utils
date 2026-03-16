# nlkart-utils - Python Utility Scripts

Three independent utility scripts that enhance the nlkart e-commerce platform: Bayesian product ratings, intelligent offer/discount matching, and event-based notification generation. All scripts connect directly to the SQL Server database.

## Tech Stack

| Technology | Purpose |
|-----------|---------|
| Python 3.11+ | Runtime |
| PyODBC 4.0+ | SQL Server ODBC connection |
| SQL Server | Database (nlkart_db) |

## Features

### 1. Rating Algorithm (`rating_algorithm.py`)

Calculates fair product ratings using the **Bayesian Weighted Average** formula, solving the "cold start problem" — products with few reviews aren't unfairly penalized.

**Formula:**
```
WR = (v / (v + m)) * R + (m / (v + m)) * C

Where:
  WR = Weighted Rating (final calculated value)
  R  = Average rating for the product (from reviews)
  v  = Number of reviews for the product
  m  = Minimum reviews threshold (hardcoded: 3)
  C  = Mean rating across ALL products (global average)
```

**How it works:**
- Products with many reviews → rating stays close to their actual average
- Products with few reviews → rating is pulled toward the global average
- Products with zero reviews → rating set to 0.0

**Example:**
```
Global average (C) = 4.2, Minimum threshold (m) = 3

Product A: 50 reviews, avg 4.8
  WR = (50/53) * 4.8 + (3/53) * 4.2 = 4.77  (barely affected)

Product B: 2 reviews, avg 5.0
  WR = (2/5) * 5.0 + (3/5) * 4.2 = 4.52  (pulled toward global average)
```

**Database Impact:**
- Reads from: `ProductReviews`
- Updates: `Products.AverageRating`
- Only processes approved products

---

### 2. Offer Algorithm (`offer_algorithm.py`)

Matches products against business rules to apply the best discount. When multiple rules match, the **highest discount wins**.

**Season Map:**
```python
SEASON_MAP = {
    1: 'Winter', 2: 'Winter',     # Jan-Feb
    3: 'Spring', 4: 'Spring',     # Mar-Apr
    5: 'Summer', 6: 'Summer', 7: 'Summer',  # May-Jul
    8: 'Monsoon', 9: 'Monsoon',   # Aug-Sep
    10: 'Autumn', 11: 'Autumn',   # Oct-Nov
    12: 'Winter'                   # Dec
}
```

**Matching Criteria (all must pass):**

| Criteria | Rule Field | Logic |
|----------|-----------|-------|
| Category | CategoryId | Product must be in this category (null = all) |
| Season | SeasonTag | Current month's season must match (null = all) |
| Price Range | MinPrice / MaxPrice | Product price within range (null = no limit) |
| Date Range | StartDate / EndDate | Today within range (null = no limit) |
| Active | IsActive | Must be 1 |

**Example with seed data (March = Spring):**
```
Rule: "Electronics Weekend Deal" — 10% off, Electronics, price Rs.1000-5000
  → Matches: Wireless Bluetooth Headphones (Rs.2499) ✓
  → Skips: Smartphone Stand Holder (Rs.599) ✗ (below MinPrice)

Rule: "Summer Clothing Sale" — 15% off, Clothing, Summer
  → Skips all in March (current season is Spring, not Summer)
```

**Database Impact:**
- Reads from: `OfferRules`, `Categories`
- Updates: `Products.DiscountPercent`
- Only processes approved products

---

### 3. Notification Service (`notification_service.py`)

Scans for business events and creates notifications in the database with email stubs.

**Event Types:**

| Event | Trigger | Recipient | Notification |
|-------|---------|-----------|-------------|
| **Product Approved** | Product status = 'Approved' & ReviewedAt set & not yet notified | Dealer (product owner) | "Your product '{name}' has been approved and is now visible to customers." |
| **Product Rejected** | Product status = 'Rejected' & ReviewedAt set & not yet notified | Dealer (product owner) | "Your product '{name}' was rejected. Reason: {notes}. Please update and resubmit." |
| **Low Stock Alert** | Approved product with stock 1-9 & no unread low-stock alert | Dealer (product owner) | "Your product '{name}' has only {stock} units left. Consider restocking soon." |

**Deduplication:** Checks for existing notifications with matching title before creating new ones.

**Email Stubs:** Prints email details to console (actual email sending not implemented):
```
[EMAIL] To: dealer1@nlkart.com | Subject: Product Approved: Wireless Headphones
```

**Database Impact:**
- Reads from: `Products`, `Users`
- Writes to: `Notifications` (UserId, Title, Message)
- Joins Products ↔ Users on DealerId

## Project Structure

```
nlkart-utils/
├── requirements.txt              # Dependencies (pyodbc)
├── config.py                     # Database connection config
├── rating_algorithm.py           # Bayesian rating calculation
├── offer_algorithm.py            # Discount offer matching
├── notification_service.py       # Event-based notifications
├── run_all.py                    # Master orchestrator with CLI
├── batch/                        # Windows batch runners
│   ├── run_rating.bat
│   ├── run_offers.bat
│   ├── run_notifications.bat
│   └── run_all.bat
└── .gitignore
```

## How to Run

### Prerequisites
- Python 3.11+
- SQL Server running on localhost with Windows Authentication
- `nlkart_db` database deployed (see nlkart-database repo)
- ODBC Driver 17 for SQL Server installed

### Install Dependencies

```bash
cd nlkart-utils
python -m pip install -r requirements.txt
```

### Run Individual Scripts

```bash
# Calculate product ratings
python rating_algorithm.py

# Apply discount offers
python offer_algorithm.py

# Generate notifications
python notification_service.py
```

### Run All Scripts

```bash
# Run all three sequentially
python run_all.py

# Run specific script only
python run_all.py --script rating
python run_all.py --script offers
python run_all.py --script notifications

# JSON-only output (for piping/logging)
python run_all.py --json
python run_all.py --script offers --json
```

### Windows Batch Files (Double-Click)

| Batch File | What It Runs |
|-----------|-------------|
| `batch\run_rating.bat` | rating_algorithm.py |
| `batch\run_offers.bat` | offer_algorithm.py |
| `batch\run_notifications.bat` | notification_service.py |
| `batch\run_all.bat` | run_all.py (all three) |

### Run from Admin Dashboard

These utilities can also be triggered from the **nlkart React app** via the Admin Dashboard:
1. Login as `admin` / `Testing@123`
2. Navigate to Admin Dashboard
3. Click "Calculate Ratings", "Run Offers", "Send Notifications", or "Run All"

## Database Configuration

```python
# config.py
Driver: ODBC Driver 17 for SQL Server
Server: localhost
Database: nlkart_db
Auth: Trusted_Connection=yes (Windows Integrated)
```

## Output Format

Each script returns a JSON result object:

### Rating Algorithm Output
```json
{
  "productsUpdated": 8,
  "averageChange": 0.15,
  "globalAverage": 4.23,
  "totalProductsChecked": 13
}
```

### Offer Algorithm Output
```json
{
  "productsUpdated": 5,
  "affectedCategories": ["Electronics", "Books"],
  "currentSeason": "Spring",
  "rulesChecked": 5,
  "productsChecked": 13
}
```

### Notification Service Output
```json
{
  "productApproved": 0,
  "productRejected": 0,
  "lowStock": 2,
  "totalNotifications": 2,
  "emailsQueued": 2
}
```

## Tables Referenced

| Table | Read | Write | Used By |
|-------|------|-------|---------|
| Products | Yes | AverageRating, DiscountPercent | All 3 scripts |
| ProductReviews | Yes | — | Rating Algorithm |
| OfferRules | Yes | — | Offer Algorithm |
| Categories | Yes | — | Offer Algorithm |
| Users | Yes | — | Notification Service |
| Notifications | Yes | Yes | Notification Service |

## Related Repositories

| Repo | Description |
|------|-------------|
| [nlkart](https://github.com/dlokanadham/nlkart) | React frontend |
| [nlkart-api](https://github.com/dlokanadham/nlkart-api) | Flask REST API backend |
| [nlkart-database](https://github.com/dlokanadham/nlkart-database) | SQL Server DACPAC project |
| [nlkart-trend-analyzer](https://github.com/dlokanadham/nlkart-trend-analyzer) | Analytics dashboard |

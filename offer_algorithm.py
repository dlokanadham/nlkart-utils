"""
Offer Algorithm for nlkart
Applies discounts to products based on active offer rules.

Rules are matched by:
  - Category (if specified)
  - Season tag (matched to current month)
  - Price range (min/max)
  - Date range (start/end)
  - Active flag

When multiple rules match a product, the highest discount wins.
"""
import json
import sys
from datetime import date
from config import get_connection

SEASON_MAP = {
    1: "Winter", 2: "Winter", 3: "Spring",
    4: "Spring", 5: "Summer", 6: "Summer",
    7: "Summer", 8: "Monsoon", 9: "Monsoon",
    10: "Autumn", 11: "Autumn", 12: "Winter"
}


def apply_offers():
    """Apply offer rules to all approved products."""
    conn = get_connection()
    cursor = conn.cursor()

    today = date.today()
    current_season = SEASON_MAP.get(today.month, "")

    # Get all active offer rules
    cursor.execute("""
        SELECT OfferId, Name, DiscountPercent, CategoryId, SeasonTag,
               MinPrice, MaxPrice, StartDate, EndDate
        FROM OfferRules
        WHERE IsActive = 1
    """)
    rules = cursor.fetchall()

    # Get all approved products
    cursor.execute("""
        SELECT ProductId, CategoryId, Price, DiscountPercent
        FROM Products
        WHERE ApprovalStatus = 'Approved'
    """)
    products = cursor.fetchall()

    updated_count = 0
    categories_affected = set()

    for product_id, category_id, price, current_discount in products:
        best_discount = 0.0
        matched_rule = None

        for rule in rules:
            rule_id, rule_name, discount, rule_cat, season_tag, min_price, max_price, start_date, end_date = rule

            # Check category match
            if rule_cat is not None and rule_cat != category_id:
                continue

            # Check season match
            if season_tag is not None and season_tag != current_season:
                continue

            # Check price range
            if min_price is not None and float(price) < float(min_price):
                continue
            if max_price is not None and float(price) > float(max_price):
                continue

            # Check date range
            if start_date is not None and today < start_date:
                continue
            if end_date is not None and today > end_date:
                continue

            # This rule matches - take highest discount
            if float(discount) > best_discount:
                best_discount = float(discount)
                matched_rule = rule_name

        # Update product if discount changed
        if abs(best_discount - float(current_discount)) > 0.01:
            cursor.execute("""
                UPDATE Products
                SET DiscountPercent = ?, UpdatedAt = GETUTCDATE()
                WHERE ProductId = ?
            """, best_discount, product_id)
            updated_count += 1
            if matched_rule:
                # Get category name
                cursor.execute("SELECT Name FROM Categories WHERE CategoryId = ?", category_id)
                cat_row = cursor.fetchone()
                if cat_row:
                    categories_affected.add(cat_row[0])

    conn.commit()
    cursor.close()
    conn.close()

    result = {
        "offers_applied": updated_count,
        "categories_affected": sorted(list(categories_affected)),
        "current_season": current_season,
        "active_rules_checked": len(rules),
        "total_products_checked": len(products)
    }
    return result


def main():
    print("Running nlkart Offer Algorithm...")
    print("-" * 40)
    result = apply_offers()
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        error_result = {"error": str(e)}
        print(json.dumps(error_result, indent=2))
        sys.exit(1)

"""
Rating Algorithm for nlkart
Uses Bayesian average rating (similar to IMDB's weighted rating formula).

Formula: WR = (v / (v + m)) * R + (m / (v + m)) * C
  Where:
    R = average rating for the product
    v = number of reviews for the product
    m = minimum reviews needed for reliable rating (threshold)
    C = mean rating across all products

This gives products with few reviews a rating closer to the global average,
while products with many reviews get a rating closer to their actual average.
"""
import json
import sys
from config import get_connection


def calculate_ratings():
    """Calculate Bayesian ratings for all approved products."""
    conn = get_connection()
    cursor = conn.cursor()

    # Get global stats
    cursor.execute("""
        SELECT COUNT(*), AVG(CAST(Rating AS FLOAT))
        FROM ProductReviews
    """)
    total_reviews, global_avg = cursor.fetchone()

    if total_reviews == 0 or global_avg is None:
        return {"products_updated": 0, "avg_change": 0, "message": "No reviews found"}

    # Minimum reviews threshold (use 3 for small dataset)
    m = 3
    C = global_avg

    # Get per-product review stats
    cursor.execute("""
        SELECT p.ProductId, p.AverageRating,
               COUNT(pr.ReviewId) AS ReviewCount,
               AVG(CAST(pr.Rating AS FLOAT)) AS AvgRating
        FROM Products p
        LEFT JOIN ProductReviews pr ON p.ProductId = pr.ProductId
        WHERE p.ApprovalStatus = 'Approved'
        GROUP BY p.ProductId, p.AverageRating
    """)
    products = cursor.fetchall()

    updated_count = 0
    total_change = 0.0

    for product_id, old_rating, review_count, avg_rating in products:
        if review_count > 0 and avg_rating is not None:
            v = review_count
            R = avg_rating
            # Bayesian average
            new_rating = round((v / (v + m)) * R + (m / (v + m)) * C, 2)
        else:
            new_rating = 0.0

        if old_rating is None:
            old_rating = 0.0

        if abs(new_rating - float(old_rating)) > 0.01:
            cursor.execute("""
                UPDATE Products
                SET AverageRating = ?, UpdatedAt = GETUTCDATE()
                WHERE ProductId = ?
            """, new_rating, product_id)
            total_change += abs(new_rating - float(old_rating))
            updated_count += 1

    conn.commit()
    cursor.close()
    conn.close()

    avg_change = round(total_change / max(updated_count, 1), 2)

    result = {
        "products_updated": updated_count,
        "avg_change": avg_change,
        "global_average": round(C, 2),
        "threshold": m,
        "total_products_checked": len(products)
    }
    return result


def main():
    print("Running nlkart Rating Algorithm...")
    print("-" * 40)
    result = calculate_ratings()
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        error_result = {"error": str(e)}
        print(json.dumps(error_result, indent=2))
        sys.exit(1)

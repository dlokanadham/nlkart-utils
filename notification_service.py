"""
Notification Service for nlkart
Scans for events and creates notifications for users:
  - Product approved → notify dealer
  - Product rejected → notify dealer
  - Low stock alert → notify dealer (stock < 10)
  - New order → notify dealer for each product in order
"""
import json
import sys
from config import get_connection


def process_notifications():
    """Scan for events and create notifications."""
    conn = get_connection()
    cursor = conn.cursor()

    notifications_sent = 0
    emails_queued = 0

    # 1. Notify dealers about approved products (not yet notified)
    cursor.execute("""
        SELECT p.ProductId, p.Name, p.DealerId, u.FirstName, u.Email
        FROM Products p
        JOIN Users u ON p.DealerId = u.UserId
        WHERE p.ApprovalStatus = 'Approved'
          AND p.ReviewedAt IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM Notifications n
              WHERE n.UserId = p.DealerId
                AND n.Title = 'Product Approved: ' + p.Name
          )
    """)
    approved = cursor.fetchall()
    for product_id, name, dealer_id, first_name, email in approved:
        cursor.execute("""
            INSERT INTO Notifications (UserId, Title, Message)
            VALUES (?, ?, ?)
        """, dealer_id,
            f"Product Approved: {name}",
            f"Great news! Your product '{name}' has been approved and is now visible to customers.")
        notifications_sent += 1
        print(f"  [EMAIL STUB] To: {email} | Subject: Product Approved - {name}")
        emails_queued += 1

    # 2. Notify dealers about rejected products
    cursor.execute("""
        SELECT p.ProductId, p.Name, p.DealerId, p.ReviewerNotes, u.Email
        FROM Products p
        JOIN Users u ON p.DealerId = u.UserId
        WHERE p.ApprovalStatus = 'Rejected'
          AND p.ReviewedAt IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM Notifications n
              WHERE n.UserId = p.DealerId
                AND n.Title = 'Product Rejected: ' + p.Name
          )
    """)
    rejected = cursor.fetchall()
    for product_id, name, dealer_id, notes, email in rejected:
        cursor.execute("""
            INSERT INTO Notifications (UserId, Title, Message)
            VALUES (?, ?, ?)
        """, dealer_id,
            f"Product Rejected: {name}",
            f"Your product '{name}' was rejected. Reason: {notes or 'No reason provided'}. Please update and resubmit.")
        notifications_sent += 1
        print(f"  [EMAIL STUB] To: {email} | Subject: Product Rejected - {name}")
        emails_queued += 1

    # 3. Low stock alerts (stock < 10)
    cursor.execute("""
        SELECT p.ProductId, p.Name, p.Stock, p.DealerId, u.Email
        FROM Products p
        JOIN Users u ON p.DealerId = u.UserId
        WHERE p.ApprovalStatus = 'Approved'
          AND p.Stock < 10
          AND p.Stock > 0
          AND NOT EXISTS (
              SELECT 1 FROM Notifications n
              WHERE n.UserId = p.DealerId
                AND n.Title = 'Low Stock Alert: ' + p.Name
                AND n.IsRead = 0
          )
    """)
    low_stock = cursor.fetchall()
    for product_id, name, stock, dealer_id, email in low_stock:
        cursor.execute("""
            INSERT INTO Notifications (UserId, Title, Message)
            VALUES (?, ?, ?)
        """, dealer_id,
            f"Low Stock Alert: {name}",
            f"Your product '{name}' has only {stock} units left. Consider restocking soon.")
        notifications_sent += 1
        print(f"  [EMAIL STUB] To: {email} | Subject: Low Stock - {name} ({stock} left)")
        emails_queued += 1

    conn.commit()
    cursor.close()
    conn.close()

    result = {
        "notifications_sent": notifications_sent,
        "emails_queued": emails_queued,
        "breakdown": {
            "approved_alerts": len(approved),
            "rejected_alerts": len(rejected),
            "low_stock_alerts": len(low_stock)
        }
    }
    return result


def main():
    print("Running nlkart Notification Service...")
    print("-" * 40)
    result = process_notifications()
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        error_result = {"error": str(e)}
        print(json.dumps(error_result, indent=2))
        sys.exit(1)

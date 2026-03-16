"""Master runner for all nlkart utility scripts."""
import json
import sys
import argparse

from rating_algorithm import calculate_ratings
from offer_algorithm import apply_offers
from notification_service import process_notifications


def run_all():
    """Run all utility scripts and return combined results."""
    results = {}

    print("=" * 50)
    print("  nlkart Utilities - Running All")
    print("=" * 50)

    print("\n1. Rating Algorithm")
    print("-" * 40)
    results["rating"] = calculate_ratings()
    print(json.dumps(results["rating"], indent=2))

    print("\n2. Offer Algorithm")
    print("-" * 40)
    results["offers"] = apply_offers()
    print(json.dumps(results["offers"], indent=2))

    print("\n3. Notification Service")
    print("-" * 40)
    results["notifications"] = process_notifications()
    print(json.dumps(results["notifications"], indent=2))

    print("\n" + "=" * 50)
    print("  All utilities completed!")
    print("=" * 50)

    return results


def main():
    parser = argparse.ArgumentParser(description="nlkart Utility Runner")
    parser.add_argument("--script", choices=["rating", "offers", "notifications", "all"],
                        default="all", help="Which script to run (default: all)")
    parser.add_argument("--json", action="store_true", help="Output only JSON result")
    args = parser.parse_args()

    if args.script == "rating":
        result = calculate_ratings()
    elif args.script == "offers":
        result = apply_offers()
    elif args.script == "notifications":
        result = process_notifications()
    else:
        result = run_all()

    if args.json:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        error_result = {"error": str(e)}
        print(json.dumps(error_result, indent=2))
        sys.exit(1)

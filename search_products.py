"""Search Amazon from Python and export products with their sales signals to CSV.

Usage
-----
    export APIFY_TOKEN=...            # Windows PowerShell: $env:APIFY_TOKEN="..."
    python search_products.py "wireless mouse"
    python search_products.py "standing desk" "desk converter" --max 60 --zip 10001
    python search_products.py "kettle" --country UK --pages 2 --min-rating 4 --no-details

For each product: ASIN, title, brand, price, list price, rating, review count,
Prime and sponsored flags, badges (Best Seller, Amazon's Choice...) and Amazon's
"bought in past month" figure when Amazon shows it. Prints the products ranked by
that figure and writes every product to a CSV.
"""
import argparse
import csv
import os
import re
import sys

from apify_client import ApifyClient

ACTOR_ID = "transparent_meteorite/amazon-product-search"
CSV_FIELDS = [
    "asin", "title", "brand", "price", "listPrice", "currency", "rating", "reviewCount",
    "isPrime", "isSponsored", "badges", "boughtInPastMonth", "url", "marketplace", "scrapedAt",
]
COUNTRIES = ["US", "CA", "UK", "DE", "IT", "ES", "NL", "SE", "PL", "BE", "IN", "JP", "AU",
             "MX", "BR", "AE", "SA", "SG", "TR"]
SORTS = ["relevance", "price-asc", "price-desc", "avg-rating", "newest", "best-sellers"]


def run_actor(token: str, run_input: dict) -> list[dict]:
    """Start the actor, wait for it to finish, return the dataset rows.

    Works with apify-client 1.x/2.x (call() returns a dict) and 3.x (returns a model).
    """
    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        sys.exit("The actor run did not start.")
    if isinstance(run, dict):
        status, dataset_id = run.get("status"), run.get("defaultDatasetId")
    else:
        status, dataset_id = run.status, run.default_dataset_id
    status = str(getattr(status, "value", status))
    if status != "SUCCEEDED":
        sys.exit(f"The actor run ended with status {status}.")
    return list(client.dataset(dataset_id).iterate_items())


def bought_number(text) -> int:
    """'10K+ bought in past month' -> 10000. Returns 0 when Amazon shows no figure."""
    m = re.search(r"([\d.,]+)\s*([KkMm]?)\+?\s*bought", str(text or ""))
    if not m:
        return 0
    n = float(m.group(1).replace(",", ""))
    return int(n * {"k": 1_000, "m": 1_000_000}.get(m.group(2).lower(), 1))


def flat(value):
    if isinstance(value, list):
        return " | ".join(str(v) for v in value)
    return value


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("keywords", nargs="+", help="search keywords")
    p.add_argument("--country", default="US", choices=COUNTRIES, help="Amazon site")
    p.add_argument("--zip", help="delivery ZIP or postcode, so prices and delivery match that location")
    p.add_argument("--max", type=int, default=30, help="maximum products for the run (you pay per product)")
    p.add_argument("--pages", type=int, default=1, help="search result pages per keyword")
    p.add_argument("--sort", choices=SORTS, help="sort order of the Amazon search")
    p.add_argument("--min-rating", choices=["1", "2", "3", "4", "4.5"], help="minimum star rating")
    p.add_argument("--prime-only", action="store_true", help="only Prime-eligible products")
    p.add_argument("--no-details", action="store_true", help="skip opening each product page (faster, fewer fields)")
    p.add_argument("--show", type=int, default=10, help="products to print")
    p.add_argument("--csv", default="amazon_products.csv")
    a = p.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # names with emoji on a Windows console

    token = os.getenv("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify console > Settings > API & Integrations).")

    run_input = {
        "keywords": a.keywords,
        "countryCode": a.country,
        "maxItems": a.max,
        "maxPages": a.pages,
        "primeOnly": a.prime_only,
        "scrapeProductDetails": not a.no_details,
    }
    if a.zip:
        run_input["zipCode"] = a.zip
    if a.sort:
        run_input["sort"] = a.sort
    if a.min_rating:
        run_input["minRating"] = a.min_rating

    products = run_actor(token, run_input)

    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in products:
            w.writerow({k: flat(r.get(k)) for k in CSV_FIELDS})
    print(f"{len(products)} products -> {a.csv}\n")

    print("Ranked by Amazon's 'bought in past month' figure:")
    ranked = sorted(products, key=lambda r: (bought_number(r.get("boughtInPastMonth")), r.get("reviewCount") or 0),
                    reverse=True)
    for r in ranked[:a.show]:
        bought = bought_number(r.get("boughtInPastMonth"))
        bought = f"{bought:,}+" if bought else "-"
        price = r.get("price")
        price = f"{price:.2f}" if isinstance(price, (int, float)) else "-"
        title = " ".join(str(r.get("title") or "").split())[:55]
        print(f"  {bought:>8}  {price:>8}  {str(r.get('rating') or '-'):>3}*  {title}")
    shown = sum(1 for r in products if bought_number(r.get("boughtInPastMonth")))
    print(f"\nAmazon showed a 'bought in past month' figure for {shown} of {len(products)} products.")


if __name__ == "__main__":
    main()

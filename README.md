# Amazon product search with sales signals, in Python

Search Amazon by keyword from Python and export every product with the signals that hint at sales: Amazon's own "bought in past month" figure (when Amazon shows it), Best Seller and Amazon's Choice badges, rating, review count, price and list price, Prime and sponsored flags. Prints the products ranked by "bought in past month" and writes all of them to a CSV. 19 Amazon sites; prices for a delivery ZIP if you give one.

```
$ python search_products.py "wireless mouse"
4 products -> amazon_products.csv

Ranked by Amazon's 'bought in past month' figure:
   10,000+      8.99  4.5*  TECKNET Wireless Mouse, 2.4G Ergonomic Computer Mouse,
   10,000+     14.85  4.4*  Logitech M185 Compact Ambidextrous 2.4 GHz Wireless Mou
   10,000+     29.99  4.6*  Logitech G305 Lightspeed Wireless Gaming Mouse - Black
   10,000+     21.99  4.4*  Logitech M240 Compact Silent Bluetooth Wireless Mouse -

Amazon showed a 'bought in past month' figure for 4 of 4 products.
```
(Real actor rows for "wireless mouse" on amazon.com from a run on 9 October 2026, replayed through this script by the offline test in `tests/`. The rows are in [`examples/sample_rows.json`](examples/sample_rows.json). A default live run returns up to 30 products.)

> **Disclosure:** I build and maintain the Apify actor this script calls, [Amazon Product Sales Signals](https://apify.com/transparent_meteorite/amazon-product-search?fpr=rnmakg). It is a paid, pay-per-result actor, and links to Apify in this README carry my referral code. The script itself is MIT licensed.

## Is there a free way?

For a few searches, the Amazon website itself: the "10K+ bought in past month" line is printed under many search results. Amazon's developer APIs are built for affiliate links and seller operations and need an approved account; the "bought in past month" line is a website label, which is why the actor reads search pages the way a logged-out shopper sees them. A homemade `requests` script works until Amazon starts answering with captchas, which happens quickly on repeated searches.

Typical uses: product research before sourcing, checking how a competitor's listing sells relative to the rest of page one, and price checks for a specific delivery area.

## Quick start

1. Create a free Apify account ([apify.com](https://apify.com/?fpr=rnmakg)). The free plan includes monthly platform credit.
2. Copy your API token from **Console > Settings > API & Integrations**.
3. Run:

```bash
git clone https://github.com/Mamoo85/amazon-product-search-python
cd amazon-product-search-python
pip install -r requirements.txt
export APIFY_TOKEN=your_token          # PowerShell: $env:APIFY_TOKEN="your_token"
python search_products.py "wireless mouse" --zip 10001
```

## Options

| Flag | Meaning | Default |
|---|---|---|
| `keywords` | One or more search keywords | |
| `--country` | One of `US CA UK DE IT ES NL SE PL BE IN JP AU MX BR AE SA SG TR` | `US` |
| `--zip` | Delivery ZIP or postcode, so prices and delivery match that location | |
| `--max` | Maximum products for the run (you pay per product) | `30` |
| `--pages` | Search result pages per keyword | `1` |
| `--sort` | `relevance`, `price-asc`, `price-desc`, `avg-rating`, `newest`, `best-sellers` | Amazon's default |
| `--min-rating` | `1`, `2`, `3`, `4` or `4.5` | |
| `--prime-only` | Only Prime-eligible products | off |
| `--no-details` | Do not open each product page: faster, search-card fields only | off |
| `--show` | Products to print | `10` |
| `--csv` | Output path | `amazon_products.csv` |

The flags map to the actor's `keywords`, `countryCode`, `zipCode`, `maxItems`, `maxPages`, `sort`, `minRating`, `primeOnly` and `scrapeProductDetails` inputs.

## Output columns

`asin, title, brand, price, listPrice, currency, rating, reviewCount, isPrime, isSponsored, badges, boughtInPastMonth, url, marketplace, scrapedAt`

`badges` is joined with ` | `. With product details on (the default), the actor returns about 40 fields per product, including seller, category breadcrumbs, feature bullets, images, variants and best-seller ranks; add field names to `CSV_FIELDS` if you need them.

## Limits

- "Bought in past month" is Amazon's own rounded label (for example "10K+"), shown only on some products. It is a floor, not an exact sales count. The script turns "10K+" into 10,000 for sorting.
- Without `--zip`, prices and delivery are for Amazon's default location for an anonymous visitor, which for amazon.com is often outside the US.
- Product data only: no customer reviews, questions or seller contact details.
- Amazon blocks a share of automated traffic. The actor retries and never solves captchas; a search that stays blocked returns nothing and costs nothing.
- At most 20 result pages per search.

## Cost

As of December 5, 2026, on the Apify free plan: $0.00093 per product row ($0.93 per 1,000), plus an actor-start charge of $0.00005 per GB of run memory. That price is the same on every Apify plan. Duplicates and blocked pages are not charged. Check the actor's Pricing tab for the current figure.

## Tests

`python -m unittest discover -s tests -v` runs the script against a fake Apify client that returns the real rows in `examples/sample_rows.json`. It checks both the apify-client 1.x/2.x and 3.x return types and that every input field sent exists in the actor's input schema. It does not call Apify.

## Related

- [Amazon Product Sales Signals on Apify](https://apify.com/transparent_meteorite/amazon-product-search?fpr=rnmakg)
- [Amazon Best Sellers Scraper](https://apify.com/transparent_meteorite/amazon-bestsellers?fpr=rnmakg): top-100 ranks per department in 21 countries. Python script: [amazon-bestsellers-python](https://github.com/Mamoo85/amazon-bestsellers-python)
- Tutorial: [Find what sells on Amazon with Python](https://mamoo85.github.io/open-data-actors/articles/amazon-bought-in-past-month-python.html)

Questions or a field you need? Open an issue here.

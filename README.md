# DeepCrawler
## Link Crawler & Broken Link Checker

A lightweight Python web crawler built with `requests` and `BeautifulSoup` to discover links starting from specified base URLs, detect broken links, track link occurrence counts, record the first referring page for each link, check HTTP status codes for internal and external links, and export a CSV report.

## Features

* **Broken Link Detection:** Useful to detect broken links (`4xx`/`5xx` HTTP status codes or connection/request errors) across both internal and external URLs so they can be quickly identified and fixed.

* **Base URLs & Scope Control:** Starts crawling from `BASE_URLS`. Pages matching `BASE_URLS` are crawled for outgoing links; external URLs are checked for reachability without crawling their outgoing links.

* **Excluded URLs:** Skips any URL matching `EXCLUDED_BASE_URLS` completely (not checked or crawled).

* **No Duplicate Crawling:** Tracks visited URLs so each URL is requested at most once, while still counting every occurrence across pages.

* **First Referrer Tracking:** Records the first page (`First Seen From`) where each URL was discovered (`Base URL` for initial seed URLs), making it easy to locate the source of any broken link.

* **CSV Report:** Exports results (`URL`, `Type`, `Seen Count`, `Status Code`, `Is Success`, `First Seen From`) sorted by `Seen Count` descending.

## Requirements

* Python 3.8+
* `requests`
* `beautifulsoup4`

Install dependencies using `requirements.txt`:

```bash
pip install -r requirements.txt
```

## Configuration

Edit the constants at the top of the script before running:

* `BASE_URLS`: List of starting URLs defining internal crawl scope.

* `EXCLUDED_BASE_URLS`: List of URL prefixes to ignore completely (for example, social media links).

* `OUTPUT_CSV`: Output file path (default: `crawl_report.csv`).

* `TIMEOUT`: Request timeout in seconds (default: `10`).

* `HEADERS`: HTTP headers sent with requests (including `User-Agent`).

## Usage

Run the script from your terminal:

```bash
python crawler.py
```

When finished, progress messages and the output file path are printed in English, and the report is saved to `crawl_report.csv` using `utf-8-sig` encoding.

## Output Columns

| Column | Description | 
| ----- | ----- | 
| `URL` | Discovered or base URL (without normalization or trailing-slash stripping). | 
| `Type` | `Internal` if it starts with any entry in `BASE_URLS`, otherwise `External`. | 
| `Seen Count` | Total number of times the URL appeared across checked internal pages (or `1` initially for base URLs). | 
| `Status Code` | HTTP status code returned by the server, or an error string on request failure. | 
| `Is Success` | `Yes` for `2xx`/`3xx` status codes, otherwise `No` (indicates a broken link). | 
| `First Seen From` | First URL that linked to this URL, or `Base URL` for seed URLs. | 

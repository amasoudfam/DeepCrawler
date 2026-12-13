from collections import deque
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import csv, requests

BASE_URLS = [
    "https://www.amasoudfam.ir",
    "http://www.algs.ir",
]

EXCLUDED_BASE_URLS = [
    "https://twitter.com",
    "https://www.twitter.com",
    "https://x.com",
    "https://telegram.me",
    "https://www.linkedin.com",
    "https://www.youtube.com",
    "https://fa.wikipedia.org",
    "https://en.wikipedia.org",
]

OUTPUT_CSV = "crawl_report.csv"
TIMEOUT = 10

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def is_excluded(url: str, excluded_urls: list) -> bool:
    return any(url.startswith(ex) for ex in excluded_urls)


def is_internal(url: str, base_urls: list) -> bool:
    return any(url.startswith(base) for base in base_urls)


def crawl():
    queue = deque()
    visited = set()
    seen_counts = {}
    first_seen_from = {}
    results = {}

    for base in BASE_URLS:
        clean_base = base.strip()
        if not clean_base or is_excluded(clean_base, EXCLUDED_BASE_URLS):
            continue
        if clean_base not in visited:
            queue.append(clean_base)
            seen_counts[clean_base] = 1
            first_seen_from[clean_base] = "Base URL"

    session = requests.Session()
    session.headers.update(HEADERS)

    while queue:
        current_url = queue.popleft()

        if current_url in visited or is_excluded(current_url, EXCLUDED_BASE_URLS):
            continue
        visited.add(current_url)

        internal = is_internal(current_url, BASE_URLS)
        link_type = "Internal" if internal else "External"
        print(f"Checking [{link_type}]: {current_url}")

        try:
            response = session.get(current_url, timeout=TIMEOUT, allow_redirects=True)
            status_code = response.status_code
            is_success = 200 <= status_code < 400

            results[current_url] = {
                "type": link_type,
                "status_code": status_code,
                "is_success": is_success,
            }

            content_type = response.headers.get("Content-Type", "")
            if internal and is_success and "text/html" in content_type:
                soup = BeautifulSoup(response.text, "html.parser")

                for tag in soup.find_all("a", href=True):
                    raw_href = tag["href"].strip()

                    if not raw_href or raw_href.startswith(("mailto:", "tel:", "javascript:", "#")):
                        continue

                    full_url = urljoin(current_url, raw_href)

                    if not full_url.startswith(("http://", "https://")):
                        continue

                    if is_excluded(full_url, EXCLUDED_BASE_URLS):
                        continue

                    seen_counts[full_url] = seen_counts.get(full_url, 0) + 1
                    if full_url not in first_seen_from:
                        first_seen_from[full_url] = current_url

                    if full_url not in visited:
                        queue.append(full_url)

        except requests.RequestException as e:
            results[current_url] = {
                "type": link_type,
                "status_code": f"Error ({type(e).__name__})",
                "is_success": False,
            }

    with open(OUTPUT_CSV, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["URL", "Type", "Seen Count", "Status Code", "Is Success", "First Seen From"])

        sorted_urls = sorted(seen_counts.keys(), key=lambda u: seen_counts[u], reverse=True)

        for url in sorted_urls:
            info = results.get(url, {"type": "Unknown", "status_code": "Not Checked", "is_success": False})
            writer.writerow([
                url,
                info["type"],
                seen_counts[url],
                info["status_code"],
                "Yes" if info["is_success"] else "No",
                first_seen_from.get(url, ""),
            ])

    print(f"\nDone! Total unique URLs processed: {len(visited)}")
    print(f"Report saved to '{OUTPUT_CSV}'.")


if __name__ == "__main__":
    crawl()
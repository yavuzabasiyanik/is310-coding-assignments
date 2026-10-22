
import csv
import time
from pathlib import Path
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://bg3.wiki"
CATEGORY_URL = BASE_URL + "/wiki/Category:Classes"
ROBOTS_URL = BASE_URL + "/robots.txt"

HEADERS = {
    "User-Agent": (
        "is310-course-scraper/1.0 "
        "(student project; yavuza2@illinois.edu)"
    )
}

session = requests.Session()
session.headers.update(HEADERS)

# Check robots.txt before scraping.
robots_response = session.get(ROBOTS_URL, timeout=10)

if robots_response.status_code != 200:
    raise SystemExit("Could not check robots.txt. Stopping.")

robots = RobotFileParser()
robots.parse(robots_response.text.splitlines())


def fetch_page(url):
    if not robots.can_fetch(HEADERS["User-Agent"], url):
        print("Not allowed by robots.txt:", url)
        return None

    # Wait between requests to reduce server load.
    time.sleep(2)

    try:
        response = session.get(url, timeout=10)
    except requests.RequestException as error:
        print("Request failed:", error)
        return None

    print(response.status_code, url)

    if response.status_code == 403:
        raise SystemExit("Site blocked this request. Stop scraping.")

    if response.status_code != 200:
        return None

    if "Just a moment..." in response.text or \
       "Enable JavaScript and cookies" in response.text:
        raise SystemExit("Site requires browser verification.")

    return BeautifulSoup(response.text, "html.parser")


# Level 1: scrape the list of classes.
category_page = fetch_page(CATEGORY_URL)

if category_page is None:
    raise SystemExit("Could not load the category page.")

classes = []

for link in category_page.select("#mw-pages .mw-category a"):
    name = link.get_text(strip=True)
    url = urljoin(BASE_URL, link["href"])
    classes.append((name, url))

print("Found", len(classes), "classes")

if not classes:
    raise SystemExit("No classes found. Check the HTML selector.")


# Level 2: visit each class article.
results = []

for name, url in classes:
    page = fetch_page(url)

    if page is None:
        continue

    content = page.select_one(".mw-parser-output")

    if content is None:
        print("Article content missing:", name)
        continue

    text = content.get_text(" ", strip=True)
    word_count = len(text.split())

    links = set()

    for link in content.select("a[href]"):
        href = link["href"]

        if href.startswith("/wiki/"):
            links.add(href.split("#")[0])

    results.append({
        "class_name": name,
        "word_count": word_count,
        "unique_internal_links": len(links),
        "url": url
    })


# Save the measurements as CSV.
output_file = Path(__file__).with_name("wiki_data.csv")

with output_file.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "class_name",
            "word_count",
            "unique_internal_links",
            "url"
        ]
    )

    writer.writeheader()
    writer.writerows(results)

print("Saved", len(results), "rows to", output_file)

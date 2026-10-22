# Community Wiki Web Scraping

## Wiki and Research Question

For this assignment, I chose [Baldur's Gate 3 Wiki](https://bg3.wiki), a community-maintained wiki about the video game Baldur's Gate 3.

My research question is: **Which character classes have the most extensive documentation on the wiki?**

I chose this wiki because I'm interested in video games and wanted to compare how much information is available for different character classes. This data could be useful for researchers studying how gaming communities organize and share information.

## Scraping Method

I used Python with the `requests` and `BeautifulSoup` libraries to collect data from the wiki.

My scraper starts at the Classes category page and follows links to individual character class pages. For each class, I collected:

- Class name
- Word count
- Number of unique internal links
- Page URL

I saved the collected data in a CSV file called `wiki_data.csv`.

## Robots.txt and Website Policies

Robots.txt: https://bg3.wiki/robots.txt

I checked the wiki's robots.txt file before scraping. It does not disallow the regular class and category pages I used, but it restricts certain areas such as API endpoints, special pages, and search-related URLs.

I also reviewed the wiki's [copyright policy](https://bg3.wiki/wiki/bg3wiki:Copyrights) and [community rules](https://bg3.wiki/wiki/bg3wiki:Content_rules).

My scraper uses an identifying User-Agent, waits two seconds between requests, and checks HTTP response codes before parsing pages. It collects numerical measurements rather than copying complete articles.

## Results

My scraper successfully collected data from 12 character class pages on the Baldur's Gate 3 Wiki.

Warlock had the highest word count with 2,674 words, followed closely by Cleric with 2,664 words. Barbarian had the lowest word count with 1,272 words.

When looking at internal links, Cleric had the most with 306 unique links, followed by Wizard with 303. Rogue had the fewest with 153.

These results show that some character classes have more extensive documentation and links than others.

## Reflection

Although I collected word counts and internal link counts, these numbers don't necessarily tell us which classes are the most popular or important in the game. A class with more words might simply have more complicated mechanics that need additional explanations. Some pages may also have more links because of how the wiki is organized.

It would be incorrect to assume that Warlock is the most popular class just because it has the highest word count. The data tells us more about how the community documents different classes than how players actually use them.

## Files

- `wiki_scraping.py`: Python script used to scrape the wiki.
- `wiki_data.csv`: CSV file containing the collected data.
- `first_web_scraper.py`: Python file from the earlier web scraping exercise.

## How to Run

Install the required libraries:

```bash
pip install requests beautifulsoup4
```

Replace `YOUR_NETID` in the script's User-Agent with your Illinois NetID.

Run the scraper:

```bash
python wiki_scraping.py
```

The script generates `wiki_data.csv` in the same directory.
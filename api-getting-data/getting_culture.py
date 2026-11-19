"""
GETting Culture Across APIs

Two APIs about chess culture:
  1. Wikipedia's MediaWiki Action API (https://en.wikipedia.org/w/api.php)
  2. Chess.com's Published-Data API (https://api.chess.com/pub/...)

The script:
  - asks Wikipedia for the members of "Category:World chess champions"
  - asks Chess.com for player profiles and ratings
  - connects the two: takes each Chess.com player's display name, searches
    Wikipedia for it, and records the matched article, a short extract, and
    how many other-language Wikipedias have an article about that person
  - saves only the cleaned item data as JSON

Neither API needs a key. Both get a descriptive User-Agent (Chess.com
returns 403 Forbidden without one).
"""

import json
import time
from pathlib import Path

import requests
from rich.console import Console
from rich.table import Table

console = Console()

HEADERS = {
    "User-Agent": "IS310-GettingCulture/1.0 (UIUC student homework; github.com/yavuzabasiyanik)"
}
WIKI_API = "https://en.wikipedia.org/w/api.php"
CHESS_API = "https://api.chess.com/pub"
OUTPUT_DIR = Path(__file__).parent
PAUSE = 2  # seconds between requests, to be polite

# Chess.com usernames to look up. Mostly well-known players, plus:
#   - "hou_yifan": looks like the women's world champion, but is it her?
#   - a username that does not exist, to exercise error handling
CHESSCOM_USERNAMES = [
    "magnuscarlsen",
    "hikaru",
    "fabianocaruana",
    "lachesisq",
    "gukeshdommaraju",
    "rpragchess",
    "chesswarrior7197",
    "firouzja2003",
    "danielnaroditsky",
    "gothamchess",
    "alexandrabotez",
    "annacramling",
    "hou_yifan",
    "thisuserdoesnotexist123zz",
]


def get_json(url, params=None, retries=3):
    """GET a URL and return parsed JSON, or None if anything goes wrong.

    If the server says we're going too fast (429), wait and try again.
    """
    for attempt in range(retries + 1):
        try:
            response = requests.get(url, params=params, headers=HEADERS, timeout=15)
        except requests.RequestException as error:
            console.print(f"[red]Request failed for {url}: {error}[/red]")
            return None
        if response.status_code != 429 or attempt == retries:
            break
        wait = int(response.headers.get("Retry-After", 5 * (attempt + 1)))
        console.print(f"[yellow]429 Too Many Requests from {url}, waiting {wait}s...[/yellow]")
        time.sleep(wait)

    if response.status_code != 200:
        console.print(f"[yellow]{url} returned status {response.status_code}[/yellow]")
        return None

    try:
        return response.json()
    except ValueError:
        console.print(f"[red]{url} did not return valid JSON[/red]")
        return None


# ---------------------------------------------------------------------------
# 1. MediaWiki Action API
# ---------------------------------------------------------------------------

def get_world_champions():
    """Return all article titles in Category:World chess champions."""
    params = {
        "action": "query",
        "list": "categorymembers",
        "cmtitle": "Category:World chess champions",
        "cmnamespace": 0,  # articles only, no subcategories
        "cmlimit": "max",
        "format": "json",
    }
    data = get_json(WIKI_API, params)
    if data is None:
        return []
    return [
        {"pageid": member["pageid"], "title": member["title"]}
        for member in data["query"]["categorymembers"]
    ]


def find_wikipedia_article(name):
    """Search Wikipedia for a person's name and return info on the top hit.

    Adds "chess" to the search so that, e.g., "Anna Cramling" doesn't
    match a random namesake. Returns None if nothing is found.
    """
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": f"{name} chess",
        "gsrlimit": 1,
        "prop": "extracts|langlinks|info",
        "exintro": 1,
        "explaintext": 1,
        "exsentences": 2,
        "lllimit": "max",
        "inprop": "url",
        "format": "json",
    }
    data = get_json(WIKI_API, params)
    if data is None or "query" not in data:
        return None

    page = next(iter(data["query"]["pages"].values()))
    return {
        "wiki_title": page["title"],
        "wiki_url": page.get("fullurl"),
        "wiki_extract": page.get("extract", "").strip(),
        "wiki_language_count": len(page.get("langlinks", [])) + 1,  # +1 for English
    }


# ---------------------------------------------------------------------------
# 2. Chess.com Published-Data API
# ---------------------------------------------------------------------------

def get_chesscom_player(username):
    """Return a cleaned dict of profile + rating data, or None if not found."""
    profile = get_json(f"{CHESS_API}/player/{username}")
    if profile is None:
        return None

    time.sleep(PAUSE)
    stats = get_json(f"{CHESS_API}/player/{username}/stats") or {}

    def rating(kind):
        return stats.get(kind, {}).get("last", {}).get("rating")

    return {
        "username": profile.get("username"),
        "display_name": profile.get("name"),
        "title": profile.get("title"),
        # country comes back as a URL like .../country/NO, keep the code
        "country": profile.get("country", "").rsplit("/", 1)[-1] or None,
        "followers": profile.get("followers"),
        "is_streamer": profile.get("is_streamer"),
        "joined": profile.get("joined"),
        "rapid_rating": rating("chess_rapid"),
        "blitz_rating": rating("chess_blitz"),
        "bullet_rating": rating("chess_bullet"),
        "chesscom_url": profile.get("url"),
    }


# ---------------------------------------------------------------------------
# 3. Connect the two
# ---------------------------------------------------------------------------

def name_matches(display_name, wiki_title):
    """Rough check: does the Wikipedia title share a word with the display name?"""
    if not display_name or not wiki_title:
        return False
    name_words = {w.lower() for w in display_name.split() if len(w) > 2}
    title_words = {w.lower().strip("()") for w in wiki_title.split()}
    return bool(name_words & title_words)


def main():
    # --- Wikipedia ---------------------------------------------------------
    console.rule("[bold]1. MediaWiki Action API: Category:World chess champions")
    champions = get_world_champions()
    console.print(champions)
    console.print(f"[green]{len(champions)} articles in the category[/green]\n")
    time.sleep(PAUSE)

    # --- Chess.com ---------------------------------------------------------
    console.rule("[bold]2. Chess.com API: one raw-ish player profile")
    example = get_chesscom_player(CHESSCOM_USERNAMES[0])
    console.print(example)
    time.sleep(PAUSE)

    # --- Connection --------------------------------------------------------
    console.rule("[bold]3. Connecting Chess.com players to Wikipedia")
    connected = []
    for username in CHESSCOM_USERNAMES:
        console.print(f"Looking up [cyan]{username}[/cyan]...")
        player = example if username == CHESSCOM_USERNAMES[0] else get_chesscom_player(username)
        time.sleep(PAUSE)

        if player is None:
            connected.append({"username": username, "status": "not found on Chess.com"})
            continue

        if not player["display_name"]:
            player["status"] = "no display name on Chess.com, nothing to search"
            connected.append(player)
            continue

        wiki = find_wikipedia_article(player["display_name"])
        time.sleep(PAUSE)

        if wiki is None:
            player["status"] = "no Wikipedia article found"
        else:
            player.update(wiki)
            player["is_world_champion"] = any(
                c["title"] == wiki["wiki_title"] for c in champions
            )
            player["status"] = (
                "matched" if name_matches(player["display_name"], wiki["wiki_title"])
                else "search hit, but name does not match (ambiguous)"
            )
        connected.append(player)

    # --- Summary table -----------------------------------------------------
    table = Table(title="Chess.com players and their Wikipedia presence")
    for col in ["Chess.com user", "Name on Chess.com", "Title", "Blitz",
                "Followers", "Wikipedia article", "Languages", "Status"]:
        table.add_column(col)
    for p in connected:
        table.add_row(
            p.get("username", ""),
            str(p.get("display_name") or "—"),
            str(p.get("title") or "—"),
            str(p.get("blitz_rating") or "—"),
            f"{p['followers']:,}" if p.get("followers") is not None else "—",
            p.get("wiki_title", "—"),
            str(p.get("wiki_language_count", "—")),
            p["status"],
        )
    console.print(table)

    # --- Save --------------------------------------------------------------
    champions_file = OUTPUT_DIR / "wikipedia_world_champions.json"
    connected_file = OUTPUT_DIR / "chesscom_wikipedia_players.json"
    champions_file.write_text(json.dumps(champions, indent=2, ensure_ascii=False))
    connected_file.write_text(json.dumps(connected, indent=2, ensure_ascii=False))
    console.print(f"\n[green]Saved {champions_file.name} and {connected_file.name}[/green]")


if __name__ == "__main__":
    main()

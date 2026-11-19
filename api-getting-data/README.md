# GETting Culture Across APIs

For this assignment I looked at **chess culture** through two very different APIs:

1. **Wikipedia's MediaWiki Action API** (`https://en.wikipedia.org/w/api.php`)
2. **Chess.com's Published-Data API** (`https://api.chess.com/pub/...`), my second API

I picked Chess.com because I play chess (I made a chess game logger in an earlier assignment), and I was curious how the biggest commercial chess platform describes the same players that Wikipedia, a volunteer encyclopedia, writes about.

## What the script does

`getting_culture.py`:

1. **MediaWiki:** gets every article in `Category:World chess champions` (22 people) using `list=categorymembers`.
2. **Chess.com:** gets player profiles (`/pub/player/{username}`) and ratings (`/pub/player/{username}/stats`) for 14 usernames.
3. **Connects the two:** takes the display name from each Chess.com profile, searches Wikipedia for it (`generator=search` + `prop=extracts|langlinks`), and records the matched article, a two-sentence extract, how many language editions of Wikipedia cover that person, and whether they're in the world champions category.
4. **Saves only the item data** (not the raw responses) to:
   - `wikipedia_world_champions.json`: page ID and title for each champion
   - `chesscom_wikipedia_players.json`: the cleaned, connected player records

Error handling: every request checks `status_code` before parsing. A 429 (rate limited) is retried after waiting. A failed lookup is recorded with a `status` field and doesn't stop the script. One username in the list deliberately doesn't exist, to test this.

Run it with:

```bash
pip install requests rich
python getting_culture.py
```

Neither API needs a key, so there are no secrets in this folder.

## Results and what the connection showed

| Chess.com user | Name on Chess.com | Title | Wikipedia article | Languages |
|---|---|---|---|---|
| magnuscarlsen | Magnus Carlsen | GM | Magnus Carlsen | 97 |
| gukeshdommaraju | Gukesh D | GM | Gukesh Dommaraju | 67 |
| hikaru | Hikaru Nakamura | GM | Hikaru Nakamura | 59 |
| fabianocaruana | Fabiano Caruana | GM | Fabiano Caruana | 58 |
| lachesisq | Ian Nepomniachtchi | GM | Ian Nepomniachtchi | 56 |
| rpragchess | Praggnanandhaa Rameshbabu | GM | R Praggnanandhaa | 46 |
| firouzja2003 | Alireza Firouzja | GM | Alireza Firouzja | 42 |
| chesswarrior7197 | Nodirbek Abdusattorov | GM | Nodirbek Abdusattorov | 34 |
| danielnaroditsky | Daniel Naroditsky | GM | Daniel Naroditsky | 29 |
| annacramling | Anna Cramling | WFM | Anna Cramling | 27 |
| gothamchess | Levy Rozman | IM | Levy Rozman | 23 |
| alexandrabotez | Alexandra Botez | WFM | Alexandra Botez | 23 |
| hou_yifan | Rain November | — | *World Senior Chess Championship* (wrong) | — |
| thisuserdoesnotexist123zz | — | — | — (404 on Chess.com) | — |

Things I noticed:

- **Names don't line up between the two systems.** Chess.com calls the current world champion "Gukesh D", and Wikipedia calls him "Gukesh Dommaraju". Chess.com has "Praggnanandhaa Rameshbabu", and Wikipedia has "R Praggnanandhaa". This is because South Indian naming conventions (initial + given name) don't fit a "First Last" field. An exact title lookup would have failed for both. Only full-text search worked, and search is a guess, not an identifier. Neither API shares an ID with the other (for example a FIDE ID or a Wikidata ID), so the connection is always fuzzy.
- **The `hou_yifan` account is not Hou Yifan.** The username looks like the former women's world champion, but the profile belongs to "Rain November", untitled, rated 1514, with 0 followers. Wikipedia search then matched it to an unrelated article. Usernames on a commercial platform are just strings that anyone can claim, so a researcher can't assume a username refers to the real person. My script flags this as `ambiguous` with a simple name-overlap check, but that check is crude.
- **Fame looks different in each dataset.** Hikaru has 1.4 million Chess.com followers but 59 Wikipedia languages. Carlsen has 335k followers but 97 languages. Levy Rozman (GothamChess) has more Chess.com followers than every GM on my list except Hikaru, but only 23 Wikipedias cover him. Chess.com measures online attention, and Wikipedia measures something like long-term "notability" across national communities.
- **Magnus Carlsen's `/stats` endpoint returns 404**, even though his profile exists. So the most famous player in the world has no ratings in the API. The documentation doesn't say why. To me this is a reminder that "missing" in an API can mean many things: private, removed, or never collected.
- **Chess.com's location data is self-reported.** Levy Rozman, an American, shows country `ES` (Spain). Firouzja shows `FR`, which is his current federation but not where Wikipedia says he's from (Iran). The `country` field is a profile setting, not a fact.

## Comparing the two APIs

The two APIs answer questions about the same players, but they assume very different users. **Wikipedia's API** asked nothing of me except a descriptive User-Agent, which is required by the [Wikimedia User-Agent policy](https://meta.wikimedia.org/wiki/User-Agent_policy). The documentation is huge and the parameters are endless (`generator`, `prop`, `list`, `continue`...). It expects a fairly technical user who might be a bot operator, a tool builder, or a researcher, and it trusts that user to behave. Its limits are soft. There is no hard number for reads, just "be considerate" and make requests one at a time. Even so, I hit a **429 Too Many Requests** on my first run when I was only pausing one second between calls, so I had to add a retry with backoff. **Chess.com's API** has no key, account, or application either. But it returns **403 Forbidden if you send no User-Agent at all**, which I found when I tested it with plain `curl`. Its [documentation](https://www.chess.com/news/view/published-data-api) says requests made one after another ("serially") are unlimited, but parallel requests may get a 429. So it allows one script at a time, not a big crawler. The data shapes are almost opposite. Chess.com gives very clean, flat JSON *about one username at a time*: one URL per player, per month of games. Getting one player is trivial. Getting "all women grandmasters from Africa" is hard unless you already know their usernames. The structure makes questions about individuals easy and questions about populations hard. Wikipedia's JSON is deeply nested (I had to dig through `query → pages → {pageid} → langlinks`). Content comes back as wikitext or HTML unless you ask the TextExtracts extension for plain text. On the other hand, it makes collections easy (categories, search, links between articles). The organizations behind them are also very different. Wikipedia is run by the **Wikimedia Foundation**, a nonprofit funded by donations, and its content is CC BY-SA, so even if the API disappeared, the full database dumps would still exist. Chess.com is a **private company** that makes money from premium memberships. Its API is a free courtesy, like Twitter's was before Freelon's "post-API age". It could be rate-limited, put behind a paywall, or shut down tomorrow, and there's no dump to fall back on, so a research project built on it is fragile. Finally, **what's missing**: Wikipedia's `Category:World chess champions` contains 22 people and *zero women*. Women champions are in a separate category (`Women's world chess champions`, 17 people, including the real Hou Yifan). So the main category quietly treats "world champion" as male unless you know to look elsewhere. The Wikipedia language counts favor players from countries with big Wikipedia communities, and the English-language search I used favors English name formats. Chess.com, meanwhile, only represents people who play *online*, on *one* commercial site, under names they chose themselves. That means it leaves out most of chess history (Steinitz, Capablanca, and Menchik never had accounts), plus players in places where Chess.com is blocked or where Lichess or local platforms are more popular. As a researcher, the "fourth kind of user" in Acker and Kreisberg's table, I felt this mismatch directly. Both APIs are designed to make *apps* easy (show this user's rating, show this article). Neither is designed to answer my kind of question ("whose chess culture gets documented?"). I had to build the bridge between them myself with fuzzy search, and the places where the bridge broke turned out to be the most interesting results.

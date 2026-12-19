import streamlit as st
import feedparser

FEEDS = [
    ("Google News · Altın", "https://news.google.com/rss/search?q=gold+market+Federal+Reserve&hl=en-US&gl=US&ceid=US:en"),
    ("Google News · Gümüş", "https://news.google.com/rss/search?q=silver+market+prices&hl=en-US&gl=US&ceid=US:en"),
    ("Google News · Petrol", "https://news.google.com/rss/search?q=crude+oil+OPEC+EIA&hl=en-US&gl=US&ceid=US:en"),
    ("Google News · Makro", "https://news.google.com/rss/search?q=Federal+Reserve+inflation+US+dollar+Treasury+yields&hl=en-US&gl=US&ceid=US:en"),
]

@st.cache_data(ttl=900, show_spinner=False)
def get_market_news():
    output, seen = [], set()
    for source, url in FEEDS:
        try:
            parsed = feedparser.parse(url)
            for entry in parsed.entries[:8]:
                title, link = entry.get("title", "").strip(), entry.get("link", "")
                if title and link and (title, link) not in seen:
                    seen.add((title, link))
                    output.append({
                        "source": source,
                        "title": title,
                        "link": link,
                        "date": entry.get("published", entry.get("updated", ""))
                    })
        except Exception:
            continue
    return output[:30]

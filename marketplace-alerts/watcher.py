"""
Facebook Marketplace console watcher.

Watches Marketplace for new Xbox Series X, Xbox Series S and PlayStation 5
listings and sends a push notification to your phone (via the free ntfy app)
the moment a new one shows up.

Your Facebook login stays on YOUR computer: the first run opens a browser
window, you log in yourself, and the session is saved in ./browser-profile.

Usage:
    python watcher.py --login     # first time only: log in to Facebook
    python watcher.py --test      # send a test notification to your phone
    python watcher.py             # start watching
"""

import argparse
import json
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE / "config.json"
SEEN_PATH = HERE / "seen.json"
PROFILE_DIR = HERE / "browser-profile"

ITEM_ID_RE = re.compile(r"/marketplace/item/(\d+)")
PRICE_RE = re.compile(r"[$£€]\s?([\d,]+(?:\.\d{1,2})?)")


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def log(msg: str) -> None:
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}", flush=True)


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        sys.exit(f"Missing {CONFIG_PATH.name}. Copy config.example.json to config.json and edit it.")
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def load_seen() -> set:
    try:
        return set(json.loads(SEEN_PATH.read_text(encoding="utf-8")))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def save_seen(seen: set) -> None:
    # Keep the file from growing forever.
    ids = sorted(seen)[-5000:]
    SEEN_PATH.write_text(json.dumps(ids), encoding="utf-8")


def parse_price(text: str):
    """Return the first price in the text as a float, 0 for 'Free', or None."""
    m = PRICE_RE.search(text)
    if m:
        return float(m.group(1).replace(",", ""))
    if re.search(r"\bfree\b", text, re.I):
        return 0.0
    return None


def parse_card(text: str) -> dict:
    """
    A Marketplace result card's visible text is usually:
        $450            (price, sometimes followed by a crossed-out old price)
        PS5 Disc New    (title)
        Chicago, IL     (location)
    """
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    price = None
    title = ""
    location = ""
    rest = []
    for line in lines:
        if price is None and (PRICE_RE.search(line) or line.lower() == "free"):
            price = parse_price(line)
            continue
        if PRICE_RE.fullmatch(line.replace(" ", "")):
            continue  # crossed-out "was" price
        rest.append(line)
    if rest:
        title = rest[0]
    if len(rest) > 1:
        location = rest[1]
    return {"price": price, "title": title, "location": location}


def has_word(text: str, word: str) -> bool:
    """Whole-word match, so 'stand' doesn't hit 'Standard Edition'."""
    return re.search(r"(?<!\w)" + re.escape(word.lower()) + r"(?!\w)", text) is not None


def matches(title: str, search: dict, cfg: dict) -> bool:
    t = title.lower()
    must = [w.lower() for w in search.get("title_must_include_any", [])]
    if must and not any(w in t for w in must):
        return False
    excludes = cfg.get("exclude_words", []) + search.get("exclude_words", [])
    if any(has_word(t, w) for w in excludes):
        return False
    req = cfg.get("require_any_words", [])
    if req and not any(has_word(t, w) for w in req):
        return False
    return True


def build_url(cfg: dict, search: dict) -> str:
    params = {
        "query": search["query"],
        "sortBy": "creation_time_descend",
        "exact": "false",
    }
    if cfg.get("only_condition_new", True):
        params["itemCondition"] = "new"
    if search.get("max_price"):
        params["maxPrice"] = str(int(search["max_price"]))
    if search.get("min_price"):
        params["minPrice"] = str(int(search["min_price"]))
    if cfg.get("radius_km"):
        params["radius"] = str(int(cfg["radius_km"]))
    if cfg.get("days_since_listed"):
        params["daysSinceListed"] = str(int(cfg["days_since_listed"]))
    loc = cfg.get("location", "").strip("/ ")
    base = f"https://www.facebook.com/marketplace/{loc}/search" if loc else "https://www.facebook.com/marketplace/search"
    return base + "?" + urllib.parse.urlencode(params)


# --------------------------------------------------------------------------- #
# Notifications (ntfy.sh)
# --------------------------------------------------------------------------- #
def notify(cfg: dict, title: str, message: str, click: str = "", image: str = "", priority: int = 4) -> None:
    server = cfg.get("ntfy_server", "https://ntfy.sh").rstrip("/")
    body = {
        "topic": cfg["ntfy_topic"],
        "title": title,
        "message": message,
        "priority": priority,
        "tags": ["video_game"],
    }
    if click:
        body["click"] = click
        body["actions"] = [{"action": "view", "label": "Open listing", "url": click}]
    if image:
        body["attach"] = image
    req = urllib.request.Request(
        server,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            resp.read()
    except Exception as e:  # never let a notification failure kill the watcher
        log(f"!! Notification failed: {e}")


# --------------------------------------------------------------------------- #
# Scraping
# --------------------------------------------------------------------------- #
EXTRACT_JS = """
() => {
  const out = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a[href*="/marketplace/item/"]')) {
    const m = a.getAttribute('href').match(/\\/marketplace\\/item\\/(\\d+)/);
    if (!m || seen.has(m[1])) continue;
    seen.add(m[1]);
    const img = a.querySelector('img');
    out.push({ id: m[1], text: a.innerText || '', image: img ? img.src : '' });
  }
  return out;
}
"""


def looks_logged_out(page) -> bool:
    url = page.url
    if "/login" in url or "checkpoint" in url:
        return True
    try:
        return page.locator('input[name="email"]').count() > 0 and page.locator('input[name="pass"]').count() > 0
    except Exception:
        return False


def scrape(page, url: str) -> list:
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    try:
        page.wait_for_selector('a[href*="/marketplace/item/"]', timeout=20000)
    except Exception:
        pass  # no results, or page slow; handled below
    # Scroll a little so the newest ~20-40 listings load.
    for _ in range(2):
        page.mouse.wheel(0, 2500)
        page.wait_for_timeout(1200 + random.randint(0, 800))
    return page.evaluate(EXTRACT_JS)


def open_browser(p, headless: bool):
    PROFILE_DIR.mkdir(exist_ok=True)
    return p.chromium.launch_persistent_context(
        str(PROFILE_DIR),
        headless=headless,
        viewport={"width": 1280, "height": 900},
        locale="en-US",
    )


# --------------------------------------------------------------------------- #
# Modes
# --------------------------------------------------------------------------- #
def do_login() -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        ctx = open_browser(p, headless=False)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://www.facebook.com/marketplace/")
        print("\nA browser window opened. Log in to Facebook there (incl. any 2FA).")
        input("When you can see Marketplace, come back here and press Enter... ")
        ctx.close()
    print("Saved. You can now run:  python watcher.py")


def do_watch(cfg: dict) -> None:
    from playwright.sync_api import sync_playwright

    seen = load_seen()
    first_run = len(seen) == 0
    interval = max(2.0, float(cfg.get("check_every_minutes", 4)))
    headless = bool(cfg.get("headless", False))

    with sync_playwright() as p:
        ctx = open_browser(p, headless=headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        warned_logout = False

        while True:
            new_count = 0
            for search in cfg["searches"]:
                url = build_url(cfg, search)
                try:
                    items = scrape(page, url)
                except Exception as e:
                    log(f"!! Error loading '{search['name']}': {e}")
                    continue

                if looks_logged_out(page):
                    log("!! Facebook logged you out. Run: python watcher.py --login")
                    if not warned_logout:
                        notify(cfg, "Marketplace watcher needs you",
                               "Facebook logged the watcher out. Run 'python watcher.py --login' on your computer.",
                               priority=3)
                        warned_logout = True
                    break
                warned_logout = False

                for it in items:
                    if it["id"] in seen:
                        continue
                    seen.add(it["id"])
                    card = parse_card(it["text"])
                    if not card["title"]:
                        continue
                    if not matches(card["title"], search, cfg):
                        continue
                    if card["price"] is not None and search.get("max_price") and card["price"] > search["max_price"]:
                        continue
                    if first_run:
                        continue  # don't blast you with everything already listed

                    price = "Free" if card["price"] == 0 else (f"${card['price']:,.0f}" if card["price"] is not None else "?")
                    link = f"https://www.facebook.com/marketplace/item/{it['id']}/"
                    log(f"NEW  {search['name']}: {card['title']} - {price} - {card['location']}")
                    notify(
                        cfg,
                        title=f"{price} · {search['name']}",
                        message=f"{card['title']}\n{card['location']}",
                        click=link,
                        image=it.get("image", ""),
                        priority=5,
                    )
                    new_count += 1

                # Small human-like pause between searches.
                time.sleep(random.uniform(4, 9))

            save_seen(seen)
            if first_run:
                log(f"First pass done: remembered {len(seen)} existing listings. Alerts start now.")
                first_run = False
            else:
                log(f"Checked. {new_count} new listing(s).")

            # Jitter so requests don't land on a perfectly regular schedule.
            sleep_s = interval * 60 * random.uniform(0.8, 1.25)
            quiet = cfg.get("quiet_hours")  # e.g. [1, 7] -> pause 1am-7am
            if quiet and quiet[0] <= datetime.now().hour < quiet[1]:
                sleep_s = max(sleep_s, 20 * 60)
            time.sleep(sleep_s)


def main() -> None:
    ap = argparse.ArgumentParser(description="Facebook Marketplace console watcher")
    ap.add_argument("--login", action="store_true", help="open a browser to log in to Facebook")
    ap.add_argument("--test", action="store_true", help="send a test push notification")
    ap.add_argument("--reset", action="store_true", help="forget listings already seen")
    args = ap.parse_args()

    if args.login:
        do_login()
        return

    cfg = load_config()
    if not cfg.get("ntfy_topic") or "CHANGE-ME" in cfg["ntfy_topic"]:
        sys.exit("Set a unique 'ntfy_topic' in config.json first (see README).")

    if args.test:
        notify(cfg, "Marketplace watcher", "Test notification - it works!",
               click="https://www.facebook.com/marketplace/", priority=4)
        print("Test notification sent. Check your phone.")
        return

    if args.reset and SEEN_PATH.exists():
        SEEN_PATH.unlink()

    try:
        do_watch(cfg)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()

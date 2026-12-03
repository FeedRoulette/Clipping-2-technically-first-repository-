# Marketplace Console Alerts

Get a push notification on your phone when someone lists a new **Xbox Series X**, **Xbox Series S** or **PlayStation 5** on Facebook Marketplace.

- Searches Marketplace every ~4 minutes, filtered to **Condition: New** and sorted **newest first**.
- Skips accessories, box-only listings, broken units and trade or wanted posts, plus anything over your price limit.
- Each alert shows the price, title, location and photo. Tap it to open the listing.
- Your Facebook login stays on your computer. The script never sees your password.

---

## 1. Set up your phone (2 minutes)

1. Install the free **ntfy** app ([iPhone](https://apps.apple.com/app/ntfy/id1625396347) or [Android](https://play.google.com/store/apps/details?id=io.heckel.ntfy)).
2. Tap **+** and subscribe to a topic. Choose a long, random name that nobody could guess, like `console-alerts-7Hq92xLp4`, because anyone who knows the name can read your alerts.
3. On iPhone, allow notifications when the app asks.

## 2. Set up your computer (one time)

You need **Python 3.9 or newer** ([python.org/downloads](https://www.python.org/downloads/). On Windows, tick "Add Python to PATH" during install.)

Open a terminal (Mac: **Terminal**; Windows: **Command Prompt**) inside this `marketplace-alerts` folder and run:

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

(On Mac, use `pip3` and `python3` if `pip` or `python` aren't found.)

## 3. Configure

Copy `config.example.json` to `config.json` and edit it:

| Setting | What to put |
|---|---|
| `ntfy_topic` | The same topic name you subscribed to in the app |
| `location` | Your city as it appears in the Marketplace URL. Open Marketplace in a browser, set your location, and copy the word after `/marketplace/`, e.g. `facebook.com/marketplace/`**`nyc`**`/...` or a number like `112548152092705` |
| `radius_km` | Search radius in **kilometres** (40 km ≈ 25 miles) |
| `max_price` | Highest price to alert on, set per console |
| `check_every_minutes` | How often to check. Keep it at 3 or more; checking faster is how accounts get flagged |
| `quiet_hours` | e.g. `[1, 7]` slows checks to every 20+ minutes from 1am to 7am. Use `null` to turn this off |
| `exclude_words` | Titles containing any of these are ignored |

## 4. Log in to Facebook once

```bash
python watcher.py --login
```

A browser window opens. Log in to Facebook normally, including 2FA. When you can see Marketplace, return to the terminal and press **Enter**. Your session is saved in the `browser-profile` folder. **Don't share that folder; it works like your login.**

## 5. Test the phone alert

```bash
python watcher.py --test
```

A notification should appear on your phone within a few seconds.

## 6. Start watching

```bash
python watcher.py
```

- The first pass only **remembers** the listings already up, so you aren't flooded with alerts. After that, you're alerted only about listings posted from then on.
- A Chrome window opens and runs on its own. You can minimize it, but don't close it. (`"headless": true` hides it, but Facebook is more likely to block hidden browsers.)
- Press **Ctrl+C** to stop.
- If Facebook logs you out, you'll get a phone alert telling you to run `--login` again.

### Keep it running

The script only works while your computer is on and awake.
- **Mac:** System Settings → Energy, then turn on "Prevent automatic sleeping". Or run `caffeinate -i python3 watcher.py`.
- **Windows:** Settings → System → Power, then set Sleep to "Never" while it's plugged in.

---

## Tips

- **"New" isn't always new.** Sellers often pick the wrong condition. To get only listings whose title says new, set `"require_any_words": ["new", "sealed", "unopened", "brand new"]`.
- **Too many alerts?** Lower `max_price` or add words to `exclude_words`. **Too few?** Raise `radius_km` or set `"only_condition_new": false`.
- **Start over:** `python watcher.py --reset` forgets every listing it has seen.

## Important

Automated access is against Facebook's terms. This script keeps a slow, human-like pace (one search every few minutes, random delays) to keep the risk low, but there is still some risk of a temporary account restriction. Use it at your own discretion.

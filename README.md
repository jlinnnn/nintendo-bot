# Target Nintendo Switch Bot

A Selenium automation script that searches [Target.com](https://www.target.com) for a
specific Nintendo Switch listing, opens the product page, adds it to the cart, and
dismisses the protection-plan modal. Built as a personal learning project for browser
automation with Selenium.

> ⚠️ **Disclaimer** — This project is for **educational purposes only**. Automated
> purchasing may violate a retailer's Terms of Service. It does not bypass CAPTCHAs,
> queues, or bot protection, and it stops at the cart — checkout is left to you. Use it
> responsibly and only on your own account.

## Demo

No Target account needed. The repo ships with an **offline mock storefront**, so you can
watch the full flow — search → add to cart → decline coverage — run end to end using the
exact same automation logic:

```bash
python target_bot.py --demo
```

```text
[*] Demo mode: using bundled offline storefront.
[*] Searching for: Neon Blue and Neon Red
[+] Matched: Nintendo Switch with Neon Blue and Neon Red Joy-Con
[+] Add to cart clicked.
[+] Declined protection plan.
[✓] Done. Item is in the cart — complete checkout manually.
```

| Search results | Added to cart |
| -------------- | ------------- |
| ![Search results](demo/screenshots/1-search.png) | ![Added to cart](demo/screenshots/3-added.png) |

## Features

- Searches Target's results and scrolls to locate a product by name
- Opens the product page (handles new-tab navigation)
- Adds the item to the cart with a **stale-element-safe** click helper
- Automatically declines the protection-plan / coverage modal
- Optional `--watch` mode to keep retrying at a set interval
- Optional `--headless` mode

## Requirements

- Python 3.9+
- Google Chrome
- [ChromeDriver](https://chromedriver.chromium.org/) matching your Chrome version
  (Selenium 4.6+ resolves this automatically via Selenium Manager)

## Setup

```bash
git clone https://github.com/<your-username>/nintendo-bot.git
cd nintendo-bot

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## Usage

Run with defaults:

```bash
python target_bot.py
```

Match a different product and keep retrying every 30 seconds:

```bash
python target_bot.py --product "Neon Blue and Neon Red" --watch --interval 30
```

### Options

| Flag         | Default                     | Description                                   |
| ------------ | --------------------------- | --------------------------------------------- |
| `--product`  | `Neon Blue and Neon Red`    | Product name to match in search results       |
| `--url`      | Target search URL           | Search results page to start from             |
| `--headless` | off                         | Run Chrome without a visible window           |
| `--demo`     | off                         | Run against the bundled offline mock storefront |
| `--watch`    | off                         | Retry until the item is added to the cart     |
| `--interval` | `30`                        | Seconds between attempts in `--watch` mode    |

## How it works

1. **Search** — loads the Target search URL and scrolls the results looking for a
   product link whose text contains the target name.
2. **Open** — scrolls the match into view, clicks it, and follows any new tab.
3. **Add to cart** — locates the *Add to cart* button fresh on every attempt and
   JS-clicks it. Re-locating each time avoids the `StaleElementReferenceException`
   that occurs when the DOM re-renders between finding and clicking the button.
4. **Decline coverage** — dismisses the optional protection-plan modal if it appears.

The script stops once the item is in the cart. Completing the purchase is intentionally
left to the user.

## Project structure

```
nintendo-bot/
├── target_bot.py         # main automation script
├── demo/
│   ├── store/            # offline mock storefront (HTML)
│   └── screenshots/      # README images
├── requirements.txt      # Python dependencies
├── README.md
├── LICENSE
└── .gitignore
```

## License

Released under the [MIT License](LICENSE).

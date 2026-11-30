# END3RYX WEB — starter project

A small Flask website for custom website orders, with a black/purple design and Telegram notifications.

## What's included
- Price display: 1,000 RUB; 500 RUB advance payment is described as manually verified.
- Order form: functionality, 3 colors, preset palettes, design description, extra requests, customer contact.
- Telegram notification on successful form submission.
- The server does **not** claim a request was sent if Telegram is not configured or delivery fails.
- No payment processing is included.

## Run locally on a computer
1. Install Python 3.11 or newer from https://www.python.org/downloads/
2. Open a terminal in this project folder.
3. Create and activate a virtual environment (optional but recommended):
   - Windows: `py -m venv .venv` then `.venv\Scripts\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install packages: `pip install -r requirements.txt`
5. Set environment variables before running:
   - Windows PowerShell:
     `$env:TELEGRAM_BOT_TOKEN="YOUR_BOT_TOKEN"`
     `$env:TELEGRAM_CHAT_ID="YOUR_CHAT_ID"`
   - macOS/Linux:
     `export TELEGRAM_BOT_TOKEN="YOUR_BOT_TOKEN"`
     `export TELEGRAM_CHAT_ID="YOUR_CHAT_ID"`
6. Start the server: `python app.py`
7. Open `http://127.0.0.1:5000` in a browser.

## Connect Telegram
1. In Telegram, open the official `@BotFather`.
2. Run `/newbot`, follow its prompts, and copy the token.
3. Open your new bot and press **Start** once from the Telegram account that should receive orders.
4. Obtain your private chat ID using a trusted method/tool, or use a small private test script that calls `getUpdates` after you message the bot. Never send the bot token to anyone.
5. Set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` as environment variables on your host.
6. Restart/redeploy the server and submit a test order.

## Deploy publicly
Do not use Flask's development server for a public site. Deploy with a WSGI server (for example Gunicorn on a compatible host) and set the environment variables in the hosting dashboard. Use HTTPS, enable basic abuse protection/rate limiting, and review the host's privacy and data handling settings. Hosting availability and policies vary by region.

## Important
- This is a starter version, not yet a production-ready paid service.
- The advance payment is not automatically checked. Confirm transfers in your own banking app; don't trust screenshots alone.
- Never ask customers for card numbers, CVV, passwords, or one-time banking codes.
- Before accepting real orders, clarify what exactly is included in the 1,000 RUB price, expected delivery time, revisions, hosting/domain costs, and refund terms.
- Add a privacy notice appropriate to your jurisdiction before collecting real customer contact details.
- A public website needs HTTPS and production deployment; the local URL only works on your own computer.

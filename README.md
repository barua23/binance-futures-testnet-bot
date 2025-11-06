# Simplified Binance Futures (USDT-M) Testnet Trading Bot

A compact, production-style assignment project that places **MARKET**, **LIMIT**, and **STOP-LIMIT** orders on the **Binance Futures USDT-M Testnet** using `python-binance` (REST API).

## ✅ Features
- Uses the **official Binance API** via `python-binance` (REST).
- Places **MARKET**, **LIMIT**, and **STOP-LIMIT** orders.
- Supports **BUY/SELL** sides.
- **CLI** with robust input validation and pretty JSON output.
- **Logging** of requests, responses, and errors (to `logs/bot.log`).
- Sets **leverage** and **isolated margin** automatically (non-fatal).
- Clean, reusable code structure (`BasicBot` class + CLI wrapper).

## 🔗 Testnet Base URL (as required)
This project uses **https://testnet.binancefuture.com** for all Futures API interactions.
Internally, futures endpoints live under `/fapi`, so the REST base actually used is:
`https://testnet.binancefuture.com/fapi`

## 🧰 Tech
- Python 3.9+
- `python-binance`
- `python-dotenv`
- Windows-friendly scripts included

---

## 1) Setup your **Binance Futures Testnet** account & API key
1. Register / log in to the **Binance Futures Testnet** page.
2. Create **API Key** and **Secret** on Testnet. Enable **Futures** and **Read/Trade** permissions.
3. Save the keys for the next step.

> Tip: Futures Testnet is API-only; trading UI is limited. If your key seems invalid, regenerate on the Testnet and ensure you are not using a Spot key.

## 2) Local setup
```bash
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Copy env template and fill your keys
copy .env.example .env
notepad .env
```

In `.env`, set:
```ini
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
BINANCE_FUTURES_BASE_URL=https://testnet.binancefuture.com
DEFAULT_SYMBOL=BTCUSDT
DEFAULT_LEVERAGE=5
```

## 3) How to run (Windows-friendly)
From the project root:
```
cd src
```
```bash
# MARKET order (buy 0.001 BTCUSDT)
python -m basic_bot.cli market --side BUY --qty 0.001 --symbol BTCUSDT

# LIMIT order (sell 0.001 at 95000)
python -m basic_bot.cli limit --side SELL --qty 0.001 --price 95000 --symbol BTCUSDT --tif GTC

# STOP-LIMIT (trigger at 96000, place limit 95500)
python -m basic_bot.cli stop-limit --side SELL --qty 0.001 --stop 96000 --price 95500 --symbol BTCUSDT

# Get order status
python -m basic_bot.cli status --symbol BTCUSDT --order-id 123456789

# Cancel order
python -m basic_bot.cli cancel --symbol BTCUSDT --order-id 123456789

# Show futures balances
python -m basic_bot.cli balance
```

Output is returned as **JSON** (order details, execution status or errors).

## 4) Logging
- All activity is logged to `logs/bot.log` (rotating).
- Console shows concise logs; the file has full request/response payloads.

## 5) Project layout
```text
binance-futures-testnet-bot/
├─ .env.example
├─ requirements.txt
├─ logs/
│  └─ bot.log
└─ src/
   └─ basic_bot/
      ├─ __init__.py
      ├─ bot.py       # BasicBot class + logging setup
      └─ cli.py       # CLI wrapper with argparse
```

## 6) Notes & Gotchas
- **Testnet URL** is set to `https://testnet.binancefuture.com` per the assignment.
  Some doc pages mention alternatives like `https://demo-fapi.binance.com`; this project sticks to the required URL.
- Futures **STOP-LIMIT** uses `type=STOP` with `stopPrice` (trigger) **and** `price` (limit) + `timeInForce`.
  Use `type=STOP_MARKET` for a pure stop-market (not exposed in CLI, but trivial to add).
- Quantity precision, lot size, and min notional filters depend on the symbol. If the API rejects due to filters,
  adjust `qty/price` accordingly.
- If leverage/margin-type is already set, Binance may return a specific error code; the CLI treats that as non-fatal.

## 7) Extending (Bonus ideas)
- Add **TWAP**: slice a target order into N equally-spaced child orders over T minutes.
- Add **Grid**: bracket price bands and place paired BUY/SELL limits per band.
- Add **WebSocket** user-data stream for live execution updates.
- Add **PnL** and open-position introspection (`futures_position_information`).

---

## Troubleshooting
- **Invalid API-key, IP, or permissions**: Ensure the key is **from Futures Testnet**, has **Read/Trade** enabled, and that you are pointing to the testnet URL.
- **Precision / filters errors**: Query `futures_exchange_info` and conform to `LOT_SIZE`/`PRICE_FILTER` for the symbol.

## Security
- Never commit `.env` to source control.
- Keys are read from environment variables at runtime only.
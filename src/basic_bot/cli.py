
import argparse
import json
import sys
import os

from .bot import BasicBot, setup_logging

def positive_float(x):
    try:
        v = float(x)
    except Exception:
        raise argparse.ArgumentTypeError("must be a number")
    if v <= 0:
        raise argparse.ArgumentTypeError("must be > 0")
    return v

def main():
    setup_logging()
    parser = argparse.ArgumentParser(prog="basic-bot", description="Simplified Binance Futures (USDT-M) Testnet Bot")
    parser.add_argument("--api-key", help="Binance API key (or set BINANCE_API_KEY)")
    parser.add_argument("--api-secret", help="Binance API secret (or set BINANCE_API_SECRET)")
    parser.add_argument("--base-url", default=os.getenv("BINANCE_FUTURES_BASE_URL", "https://testnet.binancefuture.com"), help="Futures Testnet base URL")
    parser.add_argument("--leverage", type=int, default=int(os.getenv("DEFAULT_LEVERAGE", "5")), help="Leverage to set before trading")
    parser.add_argument("--symbol", default=os.getenv("DEFAULT_SYMBOL", "BTCUSDT"), help="Default symbol (e.g., BTCUSDT)")

    sub = parser.add_subparsers(dest="cmd", required=True)

    # market
    p_m = sub.add_parser("market", help="Place a market order")
    p_m.add_argument("--side", required=True, choices=["BUY", "SELL"], help="Order side")
    p_m.add_argument("--qty", required=True, type=positive_float, help="Quantity (contract size)")

    # limit
    p_l = sub.add_parser("limit", help="Place a limit order")
    p_l.add_argument("--side", required=True, choices=["BUY", "SELL"])
    p_l.add_argument("--qty", required=True, type=positive_float)
    p_l.add_argument("--price", required=True, type=positive_float)
    p_l.add_argument("--tif", default="GTC", choices=["GTC", "IOC", "FOK", "GTX"])

    # stop-limit
    p_sl = sub.add_parser("stop-limit", help="Place a stop-limit order (type=STOP)")
    p_sl.add_argument("--side", required=True, choices=["BUY", "SELL"])
    p_sl.add_argument("--qty", required=True, type=positive_float)
    p_sl.add_argument("--stop", required=True, type=positive_float, help="Trigger price (stopPrice)")
    p_sl.add_argument("--price", required=True, type=positive_float, help="Execution limit price after trigger")
    p_sl.add_argument("--tif", default="GTC", choices=["GTC", "IOC", "FOK", "GTX"])

    # status
    p_s = sub.add_parser("status", help="Get order status")
    p_s.add_argument("--order-id", type=int)
    p_s.add_argument("--client-id")

    # cancel
    p_c = sub.add_parser("cancel", help="Cancel an order")
    p_c.add_argument("--order-id", type=int)
    p_c.add_argument("--client-id")

    # balance
    sub.add_parser("balance", help="Show futures account balances")

    args = parser.parse_args()

    bot = BasicBot(api_key=args.api_key, api_secret=args.api_secret, testnet=True, base_url=args.base_url)

    # optional prep: set leverage and isolated margin (won't error if already set)
    try:
        bot.set_leverage(args.symbol, args.leverage)
        bot.set_margin_type(args.symbol, "ISOLATED")
    except Exception as e:
        # Non-fatal for CLI UX
        pass

    try:
        if args.cmd == "market":
            res = bot.place_market_order(args.symbol, args.side, args.qty)
        elif args.cmd == "limit":
            res = bot.place_limit_order(args.symbol, args.side, args.qty, args.price, args.tif)
        elif args.cmd == "stop-limit":
            res = bot.place_stop_limit(args.symbol, args.side, args.qty, args.stop, args.price, args.tif)
        elif args.cmd == "status":
            if not args.order_id and not args.client_id:
                raise SystemExit("Provide --order-id or --client-id")
            res = bot.get_order(args.symbol, args.order_id, args.client_id)
        elif args.cmd == "cancel":
            if not args.order_id and not args.client_id:
                raise SystemExit("Provide --order-id or --client-id")
            res = bot.cancel_order(args.symbol, args.order_id, args.client_id)
        elif args.cmd == "balance":
            res = bot.get_balance()
        else:
            raise SystemExit("Unknown command")
        print(json.dumps(res, indent=2, default=str))
    except Exception as e:
        print(json.dumps({"error": str(e)}, indent=2))
        sys.exit(1)

if __name__ == "__main__":
    main()

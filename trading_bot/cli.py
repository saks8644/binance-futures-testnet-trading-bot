import argparse
import os
import sys
from typing import Any

from .bot.client import BinanceFuturesClient
from .bot.exceptions import TradingBotError
from .bot.logging_config import configure_logging
from .bot.orders import OrderService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place Binance Futures Testnet USDT-M orders."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, for example BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Required for LIMIT orders")
    parser.add_argument(
        "--base-url",
        default=os.getenv("BINANCE_BASE_URL", "https://testnet.binancefuture.com"),
        help="Binance Futures Testnet base URL",
    )
    parser.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Path to the log file",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and log the order without sending it to Binance",
    )
    return parser


def print_order_summary(request: dict[str, Any], dry_run: bool) -> None:
    print("\nOrder request summary")
    print("---------------------")
    print(f"Symbol:     {request['symbol']}")
    print(f"Side:       {request['side']}")
    print(f"Type:       {request['type']}")
    print(f"Quantity:   {request['quantity']}")
    if "price" in request:
        print(f"Price:      {request['price']}")
    if "timeInForce" in request:
        print(f"TimeInForce: {request['timeInForce']}")
    print(f"Mode:       {'DRY RUN' if dry_run else 'LIVE TESTNET'}")


def print_order_response(response: dict[str, Any]) -> None:
    print("\nOrder response details")
    print("----------------------")
    print(f"Order ID:     {response.get('orderId', 'n/a')}")
    print(f"Status:       {response.get('status', 'n/a')}")
    print(f"Executed Qty: {response.get('executedQty', 'n/a')}")
    print(f"Average Price: {response.get('avgPrice', 'n/a')}")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logger = configure_logging(args.log_file)

    client = BinanceFuturesClient(
        api_key=os.getenv("BINANCE_API_KEY"),
        api_secret=os.getenv("BINANCE_API_SECRET"),
        base_url=args.base_url,
        logger=logger,
    )
    orders = OrderService(client)

    try:
        request, response = orders.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            dry_run=args.dry_run,
        )
    except TradingBotError as exc:
        logger.error("Order failed: %s", exc)
        print(f"\nFailure: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        logger.exception("Unexpected failure")
        print(f"\nFailure: unexpected error: {exc}", file=sys.stderr)
        return 1

    print_order_summary(request, args.dry_run)
    print_order_response(response)
    print("\nSuccess: order processed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

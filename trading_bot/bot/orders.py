from typing import Any

from .client import BinanceFuturesClient
from .validators import validate_order_inputs


class OrderService:
    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        dry_run: bool = False,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        order = validate_order_inputs(symbol, side, order_type, quantity, price)
        request = {
            "symbol": order["symbol"],
            "side": order["side"],
            "type": order["type"],
            "quantity": order["quantity"],
        }

        if order["type"] == "LIMIT":
            request["price"] = order["price"]
            request["timeInForce"] = "GTC"

        response = self.client.place_order(request, dry_run=dry_run)
        return request, response


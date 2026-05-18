from decimal import Decimal, InvalidOperation

from .exceptions import ValidationError


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def normalize_symbol(symbol: str) -> str:
    value = symbol.strip().upper()
    if not value:
        raise ValidationError("symbol is required")
    if not value.endswith("USDT"):
        raise ValidationError("only USDT-M symbols are supported, for example BTCUSDT")
    if not value.replace("USDT", "").isalnum():
        raise ValidationError("symbol must be alphanumeric, for example BTCUSDT")
    return value


def normalize_side(side: str) -> str:
    value = side.strip().upper()
    if value not in VALID_SIDES:
        raise ValidationError("side must be BUY or SELL")
    return value


def normalize_order_type(order_type: str) -> str:
    value = order_type.strip().upper()
    if value not in VALID_ORDER_TYPES:
        raise ValidationError("order type must be MARKET or LIMIT")
    return value


def positive_decimal(value: str, field_name: str) -> str:
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be a valid number") from None

    if number <= 0:
        raise ValidationError(f"{field_name} must be greater than zero")

    return format(number.normalize(), "f")


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> dict[str, str]:
    normalized_type = normalize_order_type(order_type)
    normalized = {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "type": normalized_type,
        "quantity": positive_decimal(quantity, "quantity"),
    }

    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders")
        normalized["price"] = positive_decimal(price, "price")

    if normalized_type == "MARKET" and price is not None:
        raise ValidationError("price is only allowed for LIMIT orders")

    return normalized


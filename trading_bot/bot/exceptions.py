class TradingBotError(Exception):
    """Base exception for trading bot errors."""


class ValidationError(TradingBotError):
    """Raised when CLI input is invalid."""


class ApiError(TradingBotError):
    """Raised when Binance returns an API error."""


class ConfigurationError(TradingBotError):
    """Raised when required configuration is missing."""


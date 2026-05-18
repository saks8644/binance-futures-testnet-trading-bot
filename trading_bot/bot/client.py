import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests

from .exceptions import ApiError, ConfigurationError


class BinanceFuturesClient:
    def __init__(
        self,
        api_key: str | None,
        api_secret: str | None,
        base_url: str = "https://testnet.binancefuture.com",
        logger: logging.Logger | None = None,
        timeout: int = 10,
    ) -> None:
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logger or logging.getLogger("trading_bot")

    def place_order(self, params: dict[str, Any], dry_run: bool = False) -> dict[str, Any]:
        payload = {
            **params,
            "newOrderRespType": "RESULT",
            "timestamp": int(time.time() * 1000),
            "recvWindow": 5000,
        }

        if dry_run:
            response = self._dry_run_response(payload)
            self.logger.info("DRY_RUN request POST /fapi/v1/order params=%s", self._safe(payload))
            self.logger.info("DRY_RUN response %s", response)
            return response

        self._ensure_credentials()
        signed_payload = self._sign(payload)
        url = f"{self.base_url}/fapi/v1/order"
        headers = {"X-MBX-APIKEY": self.api_key or ""}

        self.logger.info("API request POST %s params=%s", url, self._safe(payload))
        try:
            response = requests.post(
                url,
                headers=headers,
                params=signed_payload,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("Network failure while placing order")
            raise ApiError(f"network failure while placing order: {exc}") from exc

        try:
            data = response.json()
        except ValueError:
            self.logger.error("Non-JSON API response status=%s body=%s", response.status_code, response.text)
            raise ApiError(f"non-JSON API response with status {response.status_code}") from None

        self.logger.info("API response status=%s body=%s", response.status_code, data)
        if response.status_code >= 400:
            message = data.get("msg", "unknown Binance API error") if isinstance(data, dict) else data
            raise ApiError(f"Binance API error ({response.status_code}): {message}")

        return data

    def _ensure_credentials(self) -> None:
        if not self.api_key or not self.api_secret:
            raise ConfigurationError(
                "BINANCE_API_KEY and BINANCE_API_SECRET are required unless --dry-run is used"
            )

    def _sign(self, payload: dict[str, Any]) -> dict[str, Any]:
        query_string = urlencode(payload)
        signature = hmac.new(
            (self.api_secret or "").encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return {**payload, "signature": signature}

    @staticmethod
    def _safe(payload: dict[str, Any]) -> dict[str, Any]:
        return {key: value for key, value in payload.items() if key != "signature"}

    @staticmethod
    def _dry_run_response(payload: dict[str, Any]) -> dict[str, Any]:
        order_type = payload["type"]
        quantity = str(payload["quantity"])
        return {
            "symbol": payload["symbol"],
            "orderId": 999999999,
            "clientOrderId": "dry-run",
            "transactTime": payload["timestamp"],
            "price": str(payload.get("price", "0")),
            "origQty": quantity,
            "executedQty": quantity if order_type == "MARKET" else "0",
            "avgPrice": str(payload.get("price", "0")) if order_type == "LIMIT" else "0.00",
            "status": "FILLED" if order_type == "MARKET" else "NEW",
            "timeInForce": payload.get("timeInForce", "GTC" if order_type == "LIMIT" else ""),
            "type": order_type,
            "side": payload["side"],
            "dryRun": True,
        }


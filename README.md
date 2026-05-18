# Binance Futures Testnet Trading Bot

Small Python CLI for placing `MARKET` and `LIMIT` orders on Binance Futures Testnet USDT-M.

## Setup

1. Create and activate a Python 3.10+ virtual environment.

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Install dependencies.

   ```bash
   pip install -r requirements.txt
   ```

3. Register at Binance Futures Testnet, create API credentials, and set environment variables.

   ```bash
   set BINANCE_API_KEY=your_testnet_api_key
   set BINANCE_API_SECRET=your_testnet_api_secret
   ```

   PowerShell:

   ```powershell
   $env:BINANCE_API_KEY="your_testnet_api_key"
   $env:BINANCE_API_SECRET="your_testnet_api_secret"
   ```

The default base URL is `https://testnet.binancefuture.com`.

## Run Examples

Market buy:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Limit sell:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000
```

Dry run without API credentials:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
```

Use a custom log file:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000 --log-file logs/limit_order.log
```

## Output

The CLI prints:

- order request summary
- order response details: `orderId`, `status`, `executedQty`, and `avgPrice`
- success or failure message

## Logging

API requests, responses, dry-run requests, validation failures, API errors, and network failures are logged to `logs/trading_bot.log` by default.

Sample dry-run logs are included in:

- `logs/sample_market_order.log`
- `logs/sample_limit_order.log`

Real testnet order logs will be written when you run the CLI with valid Binance Futures Testnet credentials.

## Assumptions

- This bot targets Binance Futures Testnet USDT-M only.
- Only `MARKET` and `LIMIT` orders are supported.
- `LIMIT` orders use `GTC` time in force.
- Credentials are read from `BINANCE_API_KEY` and `BINANCE_API_SECRET`.
- `--dry-run` validates input and produces representative logs without sending an order.

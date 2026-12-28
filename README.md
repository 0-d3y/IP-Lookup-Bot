# IP-Lookup-Bot

Telegram OSINT and networking bot by **S4Tech (`@0-d3y`)** providing real-time public IP geolocation, ASN/network ownership, coordinates, and timezone intelligence.

## Features

- **Strict Public IP Validation** — Validates IPv4 & IPv6 syntax via Python `ipaddress` and blocks private/loopback/reserved queries cleanly.
- **Environment-Based Secrets** — Reads `TELEGRAM_BOT_TOKEN` securely from environment variables (zero hardcoded credentials).
- **Structured Reports** — Clean monospace tables for General Info, Geolocation, Coordinates (with Google Maps link), Timezone, and Country metadata.
- **Tested & CI-Verified** — Unit tests run automatically on every push via GitHub Actions.

## Quick Start

```bash
git clone https://github.com/0-d3y/IP-Lookup-Bot.git
cd IP-Lookup-Bot
pip install -r requirements.txt
cp .env.example .env
```

Export your Telegram bot token from `@BotFather` and run:

```bash
export TELEGRAM_BOT_TOKEN="your_bot_token"
python main.py
```

## Bot Commands

| Command | Description |
| :--- | :--- |
| `/start` | Welcome message and usage example |
| `/help` | List available commands |
| `/ip <IP>` | Query public IP geolocation, ASN, and timezone data (e.g. `/ip 8.8.8.8`) |

## Testing

```bash
python -m unittest discover -s tests -v
```

## Author

- **SaMi (`@0-d3y`)** — S4Tech
- Telegram: [@ye_7q](https://t.me/ye_7q) · Instagram: [@ye.rip](https://www.instagram.com/ye.rip)

## License

MIT License — see [LICENSE](LICENSE).

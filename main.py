"""
IP-Lookup-Bot v2.0.0 — Telegram OSINT & Network Intelligence Bot by S4Tech (@0-d3y).
Security-hardened: reads TELEGRAM_BOT_TOKEN from environment, validates public IP
addresses with stdlib `ipaddress`, and formats clean Markdown intelligence tables.
"""

from __future__ import annotations

import ipaddress
import logging
import os
from typing import Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("ip-lookup-bot")

MARKDOWN_ESCAPE_CHARS = r"\_*[]()~`>#+-=|{}.!"


def escape_markdown(text: Any) -> str:
    """Escape special characters for Telegram Markdown safety."""
    value = str(text)
    for ch in MARKDOWN_ESCAPE_CHARS:
        value = value.replace(ch, "\\" + ch)
    return value


def validate_public_ip(raw_ip: str) -> tuple[bool, str]:
    """Validate that the input is a syntactically valid, globally routable IP."""
    candidate = raw_ip.strip()
    try:
        addr = ipaddress.ip_address(candidate)
    except ValueError:
        return False, "Invalid IP address format. Example: `/ip 8.8.8.8`"

    if addr.is_private or addr.is_loopback or addr.is_reserved or addr.is_multicast:
        return False, "Only public (globally routable) IP addresses can be queried."

    return True, str(addr)


def create_table(title: str, data_dict: dict[str, Any]) -> str:
    """Render a compact monospace table for non-empty fields."""
    non_empty = {k: v for k, v in data_dict.items() if v not in (None, "", "None (None)")}
    if not non_empty:
        return ""

    max_key_length = max(len(str(key)) for key in non_empty)
    border = "+" + "-" * (max_key_length + 2) + "+" + "-" * 30 + "+\n"

    lines = [f"*{escape_markdown(title)}*", "```", border.rstrip("\n")]
    for key, value in non_empty.items():
        key_str = str(key).ljust(max_key_length)
        val_str = str(value)[:28].ljust(28)
        lines.append(f"| {key_str} | {val_str} |")
    lines.append(border.rstrip("\n"))
    lines.append("```")
    return "\n".join(lines)


def format_lookup_response(ip: str, info: dict[str, Any]) -> str:
    """Build the complete Telegram Markdown report from lookup payload."""
    region = info.get("Region")
    region_code = info.get("Region Code")
    region_display = f"{region} ({region_code})" if region and region_code else region

    general_info = {
        "IP": info.get("IP Address", ip),
        "Network": info.get("Network"),
        "Version": info.get("Version"),
        "Organization": info.get("Organization"),
        "ASN": info.get("ASN Number"),
    }
    location_info = {
        "City": info.get("City"),
        "Region": region_display,
        "Country": info.get("Country"),
        "ISO Code": info.get("Country ISO Code"),
        "Postal Code": info.get("Postal Code"),
    }
    coordinates_info = {
        "Latitude": info.get("Latitude"),
        "Longitude": info.get("Longitude"),
    }
    time_info = {
        "Timezone": info.get("Timezone"),
        "UTC Offset": info.get("UTC Offset"),
    }
    country_info = {
        "Capital": info.get("Country Capital"),
        "Calling Code": info.get("Country Calling Code"),
        "Currency": info.get("Currency"),
        "Population": info.get("Country Population"),
    }

    sections = [
        f"*IP Lookup Results for `{escape_markdown(ip)}`*",
        create_table("GENERAL INFORMATION", general_info),
        create_table("GEOLOCATION", location_info),
        create_table("COORDINATES", coordinates_info),
        create_table("TIMEZONE", time_info),
        create_table("COUNTRY INFO", country_info),
    ]
    body = "\n\n".join(s for s in sections if s)

    lat, lon = info.get("Latitude"), info.get("Longitude")
    if lat is not None and lon is not None:
        body += f"\n\nMap: [Google Maps](https://maps.google.com/?q={lat},{lon})"

    body += "\n\n*Powered by S4Tech (@0-d3y)*"
    return body


def create_bot(token: str):
    """Initialize and wire Telegram bot command handlers."""
    import telebot
    from ip_info_ye import ip_info

    bot = telebot.TeleBot(token, parse_mode="Markdown")

    @bot.message_handler(commands=["start"])
    def start_cmd(message):
        welcome = (
            "*Welcome to IP Lookup Bot (S4Tech)*\n\n"
            "Query geolocation, ASN ownership, and timezone intelligence for any public IP.\n\n"
            "Usage: `/ip 8.8.8.8`\n"
            "Type `/help` for available commands."
        )
        bot.reply_to(message, welcome)

    @bot.message_handler(commands=["help"])
    def help_cmd(message):
        help_text = (
            "*Available Commands:*\n\n"
            "`/ip <IP_address>` — Inspect public IPv4/IPv6 intelligence\n"
            "`/start` — Welcome message\n"
            "`/help` — Show this help guide\n\n"
            "Example: `/ip 1.1.1.1`"
        )
        bot.reply_to(message, help_text)

    @bot.message_handler(commands=["ip"])
    def ip_lookup_cmd(message):
        parts = (message.text or "").strip().split()
        if len(parts) != 2:
            bot.reply_to(message, "Usage: `/ip <IP_address>`")
            return

        is_valid, ip_or_err = validate_public_ip(parts[1])
        if not is_valid:
            bot.reply_to(message, ip_or_err)
            return

        try:
            data = ip_info(ip_or_err)
            if not data or data.get("status") != "success":
                bot.reply_to(message, "No information found for that IP address.")
                return

            report = format_lookup_response(ip_or_err, data.get("response", {}))
            bot.reply_to(message, report)
        except Exception as exc:  # noqa: BLE001
            logger.exception("IP lookup failed for %s", ip_or_err)
            bot.reply_to(message, f"Lookup error: `{escape_markdown(exc)}`")

    return bot


def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit(
            "Error: TELEGRAM_BOT_TOKEN environment variable is not set.\n"
            "Copy .env.example to .env and export TELEGRAM_BOT_TOKEN before running."
        )
    bot = create_bot(token)
    logger.info("IP-Lookup-Bot v2.0.0 started (S4Tech / @0-d3y)")
    bot.infinity_polling(skip_pending=True)


if __name__ == "__main__":
    main()

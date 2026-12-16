"""Constants for the MemCard Pro integration."""

from datetime import timedelta

DOMAIN = "memcardpro"
DEFAULT_NAME = "MemCard Pro"
MANUFACTURER = "8BitMods"

CONF_HOST = "host"

CURRENT_STATE_ENDPOINT = "/api/currentState"
SETTINGS_ENDPOINT = "/api/settings"
CHANNEL_ENDPOINT = "/api/channel"
VERSION_ENDPOINT = "/api/version"

CURRENT_STATE_INTERVAL = timedelta(seconds=5)
SETTINGS_INTERVAL = timedelta(seconds=30)
FIRMWARE_INTERVAL = timedelta(minutes=5)
RELEASE_INTERVAL = timedelta(hours=6)

REQUEST_TIMEOUT = 5
MAX_TIMEOUTS = 3

RELEASE_URLS = {
    "memcard-pro": (
        "https://distribution.appcake.co.uk/api/install/get-data"
        "?publicId=public&orgName=8bitmods&appName=memcard-pro"
    ),
    "memcard-pro-gc": (
        "https://distribution.appcake.co.uk/api/install/get-data"
        "?publicId=public&orgName=8bitmods&appName=memcard-pro-gc"
    ),
    "memcard-pro2": (
        "https://distribution.appcake.co.uk/api/install/get-data"
        "?publicId=public&orgName=8bitmods&appName=memcard-pro2"
    ),
}

# MemCard Pro for Home Assistant

Home Assistant integration for 8BitMods MemCard PRO, MemCard PRO GC, and
MemCard PRO2 devices. This is not an official integration and has no affiliation with 8BitMods or the MemCard PRO products.

## Compatibility

This integration is compatible only with **WebUI v1.0**. WebUI v1.0 may need to
be selected or configured manually from the physical device before adding the
integration in Home Assistant.

The device must expose its local API over HTTP. This integration is intended to connect directly to the MemCard Pro locally on port 80. HTTPS proxy traffic is currently not supported.

## Required hardware

This integration interfaces with stock/unmodified MemCard PRO devices. You can buy them from [8BitMods](https://8bitmods.com/accessories/memcard-pro/).

**Disclaimer:** So far this integration has only been tested with the MemCard PRO GC model. If you are using a different model, please open issues or PRs with your data payloads and we will add support as we discover discrepancies.

## Installation

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?repository=ha-memcardpro&category=integration&owner=funkybunch)

1. Install via the Home Assistant Marketplace.

2. Add **MemCard Pro** from **Settings > Devices & services**.

## Configuration

Enter the MemCard Pro's local IP address when prompted. A separate config entry
and device is created for each address, so multiple MemCard Pro devices can be
monitored from one Home Assistant instance.

Entities are added according to the fields supported by the connected hardware
and firmware. Diagnostic entities that produce noisy data are disabled by
default and can be enabled from the entity settings.

## Development

The development stack mirrors Home Assistant Core: Ruff 0.17.6 performs
linting and formatting, pytest runs the test suite, and pre-commit applies both
Ruff checks through Core's `prek` runner. A minimum of Python 3.14 is required.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements_test.txt
ruff check .
ruff format --check .
pytest
prek run --all-files
```

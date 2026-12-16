# MemCard Pro for Home Assistant

Custom Home Assistant integration for 8BitMods MemCard PRO, MemCard PRO GC, and
MemCard PRO2 devices.

## Compatibility

This integration is compatible only with **WebUI v1.0**. WebUI v1.0 may need to
be selected or configured manually from the physical device before adding the
integration in Home Assistant.

The device must expose its local API over HTTP. This integration is intended to connect directly to the MemCard Pro locally on port 80. HTTPS proxy traffic is currently not supported.

## Installation

Install this repository through HACS as a custom integration, restart Home
Assistant, and add **MemCard Pro** from **Settings > Devices & services**.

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
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements_test.txt
ruff check .
ruff format --check .
pytest
prek run --all-files
```

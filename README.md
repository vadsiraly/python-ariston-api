[![Tests](https://github.com/vadsiraly/python-ariston-api/actions/workflows/tests.yml/badge.svg)](https://github.com/vadsiraly/python-ariston-api/actions/workflows/tests.yml)
[![CodeQL](https://github.com/vadsiraly/python-ariston-api/actions/workflows/codeql.yml/badge.svg)](https://github.com/vadsiraly/python-ariston-api/actions/workflows/codeql.yml)

# python-ariston-api (Fork)

A Python module for controlling and monitoring Ariston NET devices via cloud polling.

This repository is a maintained fork of [`fustom/python-ariston-api`](https://github.com/fustom/python-ariston-api), powering the companion Home Assistant integration fork [`vadsiraly/ariston-remotethermo-home-assistant-v4`](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4). It stays rebased on upstream `main` and uses **`1.x`** versioning to avoid tag collisions with upstream `0.x` releases.

## What's different in this fork

On top of upstream's full device support, HTTP 429 rate-limit backoff, log/error redaction, and test suite, this fork adds:

- **Lydos Hybrid boost temperature support:**
  - `set_lydos_boost_temperature` / `async_set_lydos_boost_temperature` (`/boostTemperature` endpoint).
  - `boost_req_temp_value` and `set_water_heater_boost_req_temp` / `async_set_water_heater_boost_req_temp`.
  - Mode-aware `water_heater_target_temperature`, `water_heater_maximum_temperature`, and temperature setters: routes writes to boost temperature in both `BOOST` (`7`) and permanent boost (`8`), and caps `GREEN` mode to `SE_MAX_GREEN_SETPOINT_TEMPERATURE` (default `53.0 °C`).
- **External `aiohttp.ClientSession` reuse:** `AristonAPI`, `Ariston.async_connect()`, and `_async_connect()` accept an optional `session` parameter (e.g. Home Assistant's shared session), add `async_close()`, release pooled connections before retries/sleeps, and handle chunked (`content_length is None`) JSON responses.
- **Velis state & settings hardening:** Raises `ConnectionException` on empty plant data payloads instead of overwriting cached state, and periodically refreshes Velis `plant_settings` during state polling.

## Supported devices

- Ariston Lydos Hybrid (primary focus of this fork)
- Ariston Velis Evo / Evo2 / Lux / Lux2 / Lydos / Andris 2
- Ariston Nuos Split
- Ariston Alteas One 24 / Genus One (GALEVO)
- Ariston / Elco Thision S (BSB)
- Chaffoteaux INOA S 24

## Installation

Install directly from this repository tag:

```sh
pip install "ariston@git+https://github.com/vadsiraly/python-ariston-api.git@1.0.0"
```

## Tests

Run the unit test suite with Python 3.11 or newer:

```sh
python -m unittest discover --start-directory tests --verbose
```

## Quick start

### Synchronous
```python
import ariston

raw_devices = ariston.discover("username", "password")
gateway = raw_devices[0]["gw"]
device = ariston.hello("username", "password", gateway)
device.get_features()
device.update_state()
```

### Asynchronous (recommended, with optional session reuse)
```python
import aiohttp
from ariston import Ariston

async with aiohttp.ClientSession() as session:
    client = Ariston()
    await client.async_connect("username", "password", session=session)
    devices = await client.async_discover()
    device = await client.async_hello(devices[0]["gw"])
    await device.async_get_features()
    await device.async_update_state()
    await device.async_update_energy()
```

## Credits & License

Forked from [`fustom/python-ariston-api`](https://github.com/fustom/python-ariston-api). Licensed under the [MIT License](LICENSE).

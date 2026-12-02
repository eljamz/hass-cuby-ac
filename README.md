# Cuby Smart for Home Assistant

An **unofficial** Home Assistant integration for [Cuby](https://cuby.mx/) devices. It controls air conditioners through Cuby A/C controllers and reads the gas tank level from Cuby Helios sensors.

It uses the official [Cuby cloud API v2](https://cuby.cloud/cuby/docs/api/v2/). It is not made or supported by Cuby.

## Requirements

- Home Assistant 2025.1 or later (2026.3 or later to show the integration icon)
- A Cuby Smart app account, with your devices already set up in the app
- Internet access: everything goes through the Cuby cloud, nothing is local

## Supported devices

| Device | Models seen | What you get |
|---|---|---|
| A/C controller | 200, 400 | A/C control, room temperature and humidity |
| Cuby Helios (gas tank) | 440 | Gas level |

Other A/C controller models should work too. If you have another device type, please [open an issue](https://github.com/eljamz/hass-cuby-ac/issues) with the response from `GET /devices` (remove your email first).

## Installation

### HACS (recommended)

1. In HACS, open the menu → **Custom repositories**, and add `https://github.com/eljamz/hass-cuby-ac` as an **Integration**.
2. Search for **Cuby Smart** and download it.
3. Restart Home Assistant.

### Manual

1. Copy `custom_components/cuby` into your Home Assistant `config/custom_components/` folder, so the files sit directly in `config/custom_components/cuby/`.
2. Restart Home Assistant.

## Setup

1. Go to **Settings → Devices & services → Add integration**.
2. Search for **Cuby Smart**.
3. Sign in with your Cuby Smart app email and password.

Each Cuby on the account becomes a device in Home Assistant. If Cuby later rejects the password (for example after you change it in the app), Home Assistant shows a notification asking you to sign in again.

## Entities

### A/C controllers

| Entity | Details |
|---|---|
| Climate | On/off, target temperature (16–30 °C, whole degrees), mode (cool, heat, dry, fan only, auto), fan speed (auto, low, medium, high), vertical swing and horizontal swing. Also shows room temperature and humidity. |
| Temperature | Room temperature measured by the Cuby |
| Humidity | Room humidity measured by the Cuby |

### Cuby Helios

| Entity | Details |
|---|---|
| Gas level | Remaining gas in percent. Shows *unknown* when the sensor reports an error or has been removed. |

### Every device (diagnostic)

| Entity | Details |
|---|---|
| Connectivity | Whether the Cuby is connected to the Cuby cloud |
| Signal strength | WiFi signal in dBm |

## How it works

- **Updates:** the integration checks the Cuby cloud **once a minute**. Changes made from the Cuby app or the A/C remote show up within a minute.
- **Commands:** after you change a setting, Home Assistant waits for the Cuby to confirm it and shows the new state straight away. If the Cuby doesn't confirm (for example, it's offline), you get an error and nothing changes in Home Assistant.
- **The Cuby can't see the A/C:** it controls the A/C by infrared, like a remote. The state shown is the last command it sent. If someone uses the original remote, Home Assistant won't know.
- **Swing:** not every A/C supports vertical or horizontal swing. If yours doesn't, those settings won't do anything.
- **Offline devices:** an offline Cuby's controls and sensors show as unavailable. Its connectivity sensor stays available and shows *Disconnected*.

## Upgrading from 1.x

Version 2.0 was rewritten to match the Cuby API. The A/C control did not work in 1.x.

- The climate and gas level entities keep their IDs, so existing automations and dashboards still work.
- The old **Mode** and **Online Status** sensors were removed. Online status is now the **Connectivity** sensor. The old ones stay *unavailable*: open each one, click the gear icon, and delete it.
- The token expiration option was removed. Login tokens now renew automatically.
- After updating, restart Home Assistant fully. Reloading the integration isn't enough.

## Troubleshooting

- **Wrong email or password:** use the same login as the Cuby Smart app.
- **No devices found:** check the devices appear in the Cuby Smart app under the same account.
- **A device is unavailable:** check it's online in the Cuby Smart app and has WiFi.
- **Entities named "Mode", "Online Status" or "WiFi Signal" show unknown:** Home Assistant is still running version 1.x. Check that `config/custom_components/cuby/` contains `api.py` and `coordinator.py`, then restart.

To report a problem, turn on debug logging, reproduce it, and attach the log to an [issue](https://github.com/eljamz/hass-cuby-ac/issues). You can turn on debug logging from the integration's page (**⋮ → Enable debug logging**), or with this in `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.cuby: debug
```

## Development

```bash
python3.13 -m venv .venv
.venv/bin/pip install pytest-homeassistant-custom-component
.venv/bin/pytest
```

The tests use mocked API responses shaped like real devices (see `tests/conftest.py`).

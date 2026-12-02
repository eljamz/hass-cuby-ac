<a name="espanol"></a>
# Cuby Smart para Home Assistant

**Español** · [English version ↓](#english)

Integración **no oficial** de Home Assistant para dispositivos [Cuby](https://cuby.mx/). Controla aires acondicionados con los controladores Cuby y lee el nivel del tanque de gas con los sensores Cuby Helios.

Usa la [API v2 oficial de la nube de Cuby](https://cuby.cloud/cuby/docs/api/v2/). No está hecha ni tiene soporte de Cuby.

## Requisitos

- Home Assistant 2025.1 o más reciente (2026.3 o más reciente para ver el ícono de la integración)
- Una cuenta de la app Cuby Smart, con tus dispositivos ya configurados en la app
- Conexión a internet: todo pasa por la nube de Cuby, nada es local

## Dispositivos compatibles

| Dispositivo | Modelos vistos | Qué obtienes |
|---|---|---|
| Controlador de A/C | 200, 400 | Control del aire acondicionado, temperatura y humedad del cuarto |
| Cuby Helios (tanque de gas) | 440 | Nivel de gas |

Otros modelos de controlador de A/C también deberían funcionar. Si tienes otro tipo de dispositivo, [abre un issue](https://github.com/eljamz/hass-cuby-ac/issues) con la respuesta de `GET /devices` (quita tu correo antes).

## Instalación

### HACS (recomendado)

1. En HACS, abre el menú → **Repositorios personalizados** y agrega `https://github.com/eljamz/hass-cuby-ac` como **Integración**.
2. Busca **Cuby Smart** y descárgala.
3. Reinicia Home Assistant.

### Manual

1. Copia `custom_components/cuby` a la carpeta `config/custom_components/` de tu Home Assistant, de modo que los archivos queden directamente en `config/custom_components/cuby/`.
2. Reinicia Home Assistant.

## Configuración

1. Ve a **Configuración → Dispositivos y servicios → Agregar integración**.
2. Busca **Cuby Smart**.
3. Inicia sesión con el correo y la contraseña de tu app Cuby Smart.

Cada Cuby de la cuenta aparece como un dispositivo en Home Assistant. Si después Cuby rechaza la contraseña (por ejemplo, porque la cambiaste en la app), Home Assistant te muestra una notificación para que vuelvas a iniciar sesión.

## Entidades

### Controladores de A/C

| Entidad | Detalles |
|---|---|
| Clima | Encendido/apagado, temperatura deseada (16–30 °C, en grados enteros), modo (enfriar, calentar, secar, solo ventilador, automático), velocidad del ventilador (auto, baja, media, alta), oscilación vertical y oscilación horizontal. También muestra la temperatura y la humedad del cuarto. |
| Temperatura | Temperatura del cuarto que mide el Cuby |
| Humedad | Humedad del cuarto que mide el Cuby |

### Cuby Helios

| Entidad | Detalles |
|---|---|
| Nivel de gas | Gas restante en porcentaje. Aparece como *desconocido* cuando el sensor reporta un error o fue retirado. |

### Todos los dispositivos (diagnóstico)

| Entidad | Detalles |
|---|---|
| Conectividad | Si el Cuby está conectado a la nube de Cuby |
| Intensidad de señal | Señal WiFi en dBm |

## Cómo funciona

- **Actualizaciones:** la integración consulta la nube de Cuby **una vez por minuto**. Los cambios que hagas desde la app de Cuby aparecen en menos de un minuto.
- **Comandos:** cuando cambias un ajuste, Home Assistant espera a que el Cuby lo confirme y muestra el nuevo estado de inmediato. Si el Cuby no confirma (por ejemplo, porque está desconectado), aparece un error y nada cambia en Home Assistant.
- **El Cuby no ve el aire acondicionado:** lo controla por infrarrojo, como un control remoto. El estado que se muestra es el último comando que envió. Si alguien usa el control original del aire, Home Assistant no se entera.
- **Oscilación:** no todos los aires acondicionados tienen oscilación vertical u horizontal. Si el tuyo no la tiene, esos ajustes no hacen nada.
- **Dispositivos desconectados:** los controles y sensores de un Cuby desconectado aparecen como no disponibles. Su sensor de conectividad sigue disponible y muestra *Desconectado*.

## Actualizar desde la versión 1.x

La versión 2.0 se reescribió para coincidir con la API de Cuby. El control del aire acondicionado no funcionaba en la 1.x.

- Las entidades de clima y de nivel de gas conservan sus IDs, así que tus automatizaciones y tableros siguen funcionando.
- Se quitaron los sensores **Mode** y **Online Status**. El estado en línea ahora es el sensor de **Conectividad**. Los anteriores se quedan como *no disponibles*: abre cada uno, haz clic en el ícono de engrane y elimínalo.
- Se quitó la opción de expiración del token. Ahora el token se renueva solo.
- Después de actualizar, reinicia Home Assistant por completo. Recargar la integración no es suficiente.

## Solución de problemas

- **Correo o contraseña incorrectos:** usa el mismo inicio de sesión que en la app Cuby Smart.
- **No se encontraron dispositivos:** revisa que los dispositivos aparezcan en la app Cuby Smart con la misma cuenta.
- **Un dispositivo no está disponible:** revisa que esté en línea en la app Cuby Smart y que tenga WiFi.
- **Entidades llamadas "Mode", "Online Status" o "WiFi Signal" aparecen como desconocidas:** Home Assistant sigue usando la versión 1.x. Revisa que `config/custom_components/cuby/` tenga `api.py` y `coordinator.py`, y reinicia.

Para reportar un problema, activa el registro de depuración, reproduce el problema y adjunta el registro a un [issue](https://github.com/eljamz/hass-cuby-ac/issues). Puedes activarlo desde la página de la integración (**⋮ → Habilitar el registro de depuración**) o con esto en `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.cuby: debug
```

## Desarrollo

```bash
python3.13 -m venv .venv
.venv/bin/pip install pytest-homeassistant-custom-component
.venv/bin/pytest
```

Las pruebas usan respuestas simuladas de la API con la misma forma que las de dispositivos reales (ver `tests/conftest.py`).

---

<a name="english"></a>
# Cuby Smart for Home Assistant

[↑ Versión en español](#espanol) · **English**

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

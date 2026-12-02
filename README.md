# Cuby A/C Control Integration for Home Assistant

This custom integration (UNOFFICIAL) allows Home Assistant to control **Cuby smart A/C devices** using their HTTP API.

- You can find the official products here: https://cuby.mx/
- This integration is based in the official Cuby API: https://cuby.cloud/cuby/docs/api/v2/#/


## Installation

1. Install via **HACS**:
   - Add this repository (`https://github.com/eljamz/hass-cuby-ac`) as a custom repository in HACS.
   - Search for "Cuby A/C Control" and install.

2. Restart Home Assistant.

3. Go to Settings -> Devices & Services
4. Click "Add Integration"
5. Search for "Cuby A/C Control"
6. Enter your credentials:
   - Email: Your Cuby account email
   - Password: Your Cuby account password

If Cuby later rejects the password, Home Assistant asks you to sign in again.

## Features

For each A/C controller (for example models 200 and 400):
- A climate entity: power, target temperature (16–30 °C), mode (cool, heat, dry, fan only, auto), fan speed, and vertical and horizontal vane position (on A/Cs that support them). It also shows the room temperature and humidity.
- Temperature and humidity sensors

For each Cuby Helios gas sensor (model 440):
- Gas level in percent

For every device:
- WiFi signal strength and an online/offline sensor (diagnostic)

The integration polls the Cuby cloud once a minute.

## Troubleshooting

If you encounter any issues:
1. Check your credentials
2. Ensure your Cuby devices are online
3. Check the Home Assistant logs for detailed error messages

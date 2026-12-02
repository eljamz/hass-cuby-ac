"""Constants for the Cuby integration."""
from datetime import timedelta

DOMAIN = "cuby"

UPDATE_INTERVAL = timedelta(seconds=60)

# Hardware models that are gas tank sensors (Cuby Helios) rather than A/C
# controllers. They report temperature and humidity as "0", so they get gas
# sensors only.
GAS_MODELS = {440}

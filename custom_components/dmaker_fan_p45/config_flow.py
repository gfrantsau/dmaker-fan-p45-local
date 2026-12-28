from __future__ import annotations

import logging

import voluptuous as vol
from miio import Device
from miio.exceptions import DeviceException

from homeassistant import config_entries
from homeassistant.const import CONF_HOST

from .const import CONF_TOKEN, DOMAIN, MODEL

_LOGGER = logging.getLogger(__name__)


class DmakerFanP45ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors: dict[str, str] = {}
        if user_input:
            host = user_input[CONF_HOST].strip()
            token = user_input[CONF_TOKEN].strip().lower().replace(" ", "")
            try:
                if len(token) != 32:
                    raise ValueError
                bytes.fromhex(token)
            except ValueError:
                errors["base"] = "invalid_token"
            else:
                try:
                    device = Device(host, token, lazy_discover=False)
                    info = await self.hass.async_add_executor_job(device.info)
                    model = getattr(info, "model", None)
                    _LOGGER.debug("P45 device info from %s: %s", host, info)
                    if model != MODEL:
                        errors["base"] = "wrong_model"
                    else:
                        device_id = getattr(
                            info, "miio_device_id", None
                        ) or getattr(info, "device_id", None)
                        unique_id = str(device_id) if device_id else host
                        await self.async_set_unique_id(unique_id)
                        self._abort_if_unique_id_configured()
                        return self.async_create_entry(
                            title=f"Mijia Tower Fan 2 ({host})",
                            data={CONF_HOST: host, CONF_TOKEN: token},
                        )
                except DeviceException as err:
                    _LOGGER.debug(
                        "Cannot connect to P45 at %s: %s", host, err
                    )
                    errors["base"] = "cannot_connect"
                except (OSError, TimeoutError) as err:
                    _LOGGER.debug(
                        "P45 connection failed at %s: %s", host, err
                    )
                    errors["base"] = "cannot_connect"
                except Exception:  # noqa: BLE001
                    _LOGGER.exception(
                        "Unexpected error while connecting to P45 at %s",
                        host,
                    )
                    errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST): str,
                    vol.Required(CONF_TOKEN): str,
                }
            ),
            errors=errors,
        )

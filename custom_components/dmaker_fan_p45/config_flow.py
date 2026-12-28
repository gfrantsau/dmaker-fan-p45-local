from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from homeassistant.core import callback
from homeassistant.helpers import selector
from miio import Device
from miio.exceptions import DeviceException

from .const import (
    CONF_POLL_INTERVAL,
    CONF_TOKEN,
    DEFAULT_POLL_INTERVAL,
    DOMAIN,
    MAX_POLL_INTERVAL,
    MIN_POLL_INTERVAL,
    MODEL,
)

_LOGGER = logging.getLogger(__name__)


def _poll_interval_selector() -> selector.NumberSelector:
    """Return the common polling interval selector."""
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=MIN_POLL_INTERVAL,
            max=MAX_POLL_INTERVAL,
            step=1,
            mode=selector.NumberSelectorMode.BOX,
            unit_of_measurement="s",
        )
    )


def _poll_interval_schema(default: int) -> dict[Any, Any]:
    """Return the polling interval field for a flow schema."""
    return {
        vol.Required(
            CONF_POLL_INTERVAL,
            default=default,
        ): _poll_interval_selector(),
    }


def _config_schema() -> vol.Schema:
    """Return the initial setup form schema."""
    return vol.Schema(
        {
            vol.Required(CONF_HOST): str,
            vol.Required(CONF_TOKEN): str,
            **_poll_interval_schema(DEFAULT_POLL_INTERVAL),
        }
    )


def _clean_poll_interval(value: Any) -> int:
    """Normalize the polling interval into the supported integer range."""
    try:
        number = round(float(value))
    except (TypeError, ValueError):
        number = DEFAULT_POLL_INTERVAL
    return max(MIN_POLL_INTERVAL, min(MAX_POLL_INTERVAL, number))


class DmakerFanP45ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial setup form."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            token = user_input[CONF_TOKEN].strip().lower().replace(" ", "")
            poll_interval = _clean_poll_interval(
                user_input.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL)
            )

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
                            title=f"Mijia Smart Tower Fan 2 ({host})",
                            data={
                                CONF_HOST: host,
                                CONF_TOKEN: token,
                                CONF_POLL_INTERVAL: poll_interval,
                            },
                        )
                except DeviceException as err:
                    _LOGGER.debug(
                        "Cannot connect to P45 at %s: %s",
                        host,
                        err,
                    )
                    errors["base"] = "cannot_connect"
                except (OSError, TimeoutError) as err:
                    _LOGGER.debug(
                        "P45 connection failed at %s: %s",
                        host,
                        err,
                    )
                    errors["base"] = "cannot_connect"
                except Exception:
                    _LOGGER.exception(
                        "Unexpected error while connecting to P45 at %s",
                        host,
                    )
                    errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=_config_schema(),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        """Return the options flow for an existing config entry."""
        return DmakerFanP45OptionsFlow()


class DmakerFanP45OptionsFlow(config_entries.OptionsFlowWithReload):
    """Handle settings that can be changed after setup."""

    async def async_step_init(self, user_input=None):
        """Handle the options form."""
        if user_input is not None:
            poll_interval = _clean_poll_interval(
                user_input.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL)
            )
            return self.async_create_entry(
                title="",
                data={CONF_POLL_INTERVAL: poll_interval},
            )

        current_interval = _clean_poll_interval(
            self.config_entry.options.get(
                CONF_POLL_INTERVAL,
                self.config_entry.data.get(
                    CONF_POLL_INTERVAL,
                    DEFAULT_POLL_INTERVAL,
                ),
            )
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(_poll_interval_schema(current_interval)),
        )

from __future__ import annotations

import logging
import time
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
    UpdateFailedUnreachable,
)
from miio.exceptions import DeviceException

from .const import (
    CONF_POLL_INTERVAL,
    CONF_TOKEN,
    DEFAULT_POLL_INTERVAL,
    MAX_POLL_INTERVAL,
    MIN_POLL_INTERVAL,
    SLOW_POLL_INTERVAL_SECONDS,
)
from .miot import P45MiotClient
from .spec import FAST_PROPERTIES, PROPERTY_SPECS

_LOGGER = logging.getLogger(__name__)


class P45Coordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinate local MIoT state for one P45."""

    def __init__(self, hass, entry: ConfigEntry) -> None:
        self.hass = hass
        self.host = entry.data[CONF_HOST]
        self.token = entry.data[CONF_TOKEN]
        self.unique_id = entry.unique_id or self.host
        raw_interval = entry.options.get(
            CONF_POLL_INTERVAL,
            entry.data.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL),
        )
        try:
            self.poll_interval = max(
                MIN_POLL_INTERVAL,
                min(MAX_POLL_INTERVAL, round(float(raw_interval))),
            )
        except (TypeError, ValueError):
            self.poll_interval = DEFAULT_POLL_INTERVAL
        self.client = P45MiotClient(self.host, self.token)
        self._last_slow_poll = 0.0
        super().__init__(
            hass,
            _LOGGER,
            name="Mijia Smart Tower Fan 2",
            update_interval=timedelta(seconds=self.poll_interval),
            config_entry=entry,
            always_update=False,
        )

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            fast = await self.hass.async_add_executor_job(
                self.client.read, FAST_PROPERTIES
            )
            if not fast and not self.data:
                raise DeviceException("No MIoT properties returned")

            data = dict(self.data or {})
            data.update(fast)

            now = time.monotonic()
            if (
                not self.data
                or now - self._last_slow_poll >= SLOW_POLL_INTERVAL_SECONDS
            ):
                slow = await self.hass.async_add_executor_job(
                    self.client.read,
                    tuple(
                        name
                        for name in PROPERTY_SPECS
                        if name not in FAST_PROPERTIES
                        and PROPERTY_SPECS[name].readable
                    ),
                )
                data.update(slow)
                self._last_slow_poll = now
            return data
        except (DeviceException, OSError, TimeoutError) as err:
            if self.data:
                _LOGGER.debug(
                    "P45 refresh failed; retaining last state: %s", err
                )
                return dict(self.data)
            raise UpdateFailedUnreachable(
                f"Unable to reach dmaker.fan.p45 at {self.host}: {err}"
            ) from err
        except Exception as err:
            raise UpdateFailed(
                f"Error communicating with dmaker.fan.p45: {err}"
            ) from err

    def value(self, key: str) -> Any:
        return self.data_or_none.get(key) if self.data_or_none else None

    async def async_set_property(self, key: str, value: Any) -> None:
        if key not in PROPERTY_SPECS or not PROPERTY_SPECS[key].writable:
            raise ValueError(f"Unknown or non-writable P45 property: {key}")
        await self.hass.async_add_executor_job(
            self.client.set_property, key, value
        )
        data = dict(self.data or {})
        data[key] = value
        self.async_set_updated_data(data)
        await self.async_request_refresh()

    async def async_write_only_property(self, key: str, value: Any) -> None:
        spec = PROPERTY_SPECS[key]
        await self.hass.async_add_executor_job(
            self.client.set_raw, spec, value
        )
        await self.async_request_refresh()

    async def async_action(self, key: str) -> None:
        await self.hass.async_add_executor_job(self.client.action, key)
        await self.async_request_refresh()

    @property
    def device_info(self) -> dict[str, Any]:
        return {
            "identifiers": {("dmaker_fan_p45", self.unique_id)},
            "name": "Mijia Smart Tower Fan 2",
            "manufacturer": "Xiaomi / Mijia / Dmaker",
            "model": "dmaker.fan.p45",
            "configuration_url": f"http://{self.host}",
        }

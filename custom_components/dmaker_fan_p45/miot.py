from __future__ import annotations

import logging
from collections.abc import Iterable
from typing import Any

from miio import Device
from miio.exceptions import DeviceException

from .spec import ACTION_SPECS, PROPERTY_SPECS, MiotActionSpec, MiotPropertySpec

_LOGGER = logging.getLogger(__name__)
SUCCESS_CODES = frozenset({0, 1})


class P45MiotClient:
    """Low-level local MIoT client for dmaker.fan.p45."""

    def __init__(self, host: str, token: str) -> None:
        self.host = host
        self.token = token
        self.device = Device(host, token, lazy_discover=False)

    @staticmethod
    def _result_items(response: Any) -> list[dict[str, Any]]:
        if isinstance(response, dict):
            value = response.get("result", response)
        else:
            value = response
        if isinstance(value, dict):
            return [value]
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
        return []

    def info(self) -> Any:
        return self.device.info()

    def _send(self, command: str, parameters: Any) -> Any:
        try:
            response = self.device.send(command, parameters)
        except TypeError as err:
            raise DeviceException(f"MiIO communication error: {err}") from err
        _LOGGER.debug("MiIO %s %s -> %s", command, parameters, response)
        return response

    def _read_once(self, specs: list[MiotPropertySpec]) -> dict[str, Any]:
        payload = [
            {"did": spec.did, "siid": spec.siid, "piid": spec.piid}
            for spec in specs
        ]
        response = self._send("get_properties", payload)
        result: dict[str, Any] = {}
        by_iid = {(spec.siid, spec.piid): spec.key for spec in specs}
        by_did = {spec.did: spec.key for spec in specs}
        for item in self._result_items(response):
            if item.get("code") not in SUCCESS_CODES or "value" not in item:
                continue
            key = by_iid.get((item.get("siid"), item.get("piid")))
            if key is None:
                key = by_did.get(str(item.get("did", "")))
            if key is not None:
                result[key] = item["value"]
        return result

    def read(self, names: Iterable[str]) -> dict[str, Any]:
        specs = [PROPERTY_SPECS[name] for name in names]
        if not specs:
            return {}
        try:
            return self._read_once(specs)
        except Exception as err:
            if len(specs) == 1:
                raise
            _LOGGER.debug(
                "P45 batch read failed for %s; splitting request: %s",
                [spec.key for spec in specs],
                err,
            )
            midpoint = len(specs) // 2
            merged: dict[str, Any] = {}
            merged.update(self.read(spec.key for spec in specs[:midpoint]))
            merged.update(self.read(spec.key for spec in specs[midpoint:]))
            return merged

    def set_property(self, name: str, value: Any) -> None:
        spec = PROPERTY_SPECS[name]
        if not spec.writable:
            raise ValueError(f"Property {name} is write-only and cannot be read as state")
        self.set_raw(spec, value)

    def set_raw(self, spec: MiotPropertySpec, value: Any) -> None:
        payload = [
            {"did": spec.did, "siid": spec.siid, "piid": spec.piid, "value": value}
        ]
        response = self._send("set_properties", payload)
        items = self._result_items(response)
        if not items:
            raise DeviceException(
                f"MIoT property write returned no result: {response}"
            )
        for item in items:
            code = item.get("code")
            if code is None or code in SUCCESS_CODES:
                return
        raise DeviceException(f"MIoT property write rejected: {response}")

    def action(self, name: str, in_list: list[Any] | None = None) -> None:
        spec: MiotActionSpec = ACTION_SPECS[name]
        payload = {
            # MIoT local action calls use the service/action identifier as the
            # synthetic DID (the same convention used by xiaomi-miot).
            "did": f"{spec.siid}-{spec.aiid}",
            "siid": spec.siid,
            "aiid": spec.aiid,
            "in": list(in_list or []),
        }
        response = self._send("action", payload)
        items = self._result_items(response)
        if not items:
            raise DeviceException(f"MIoT action returned no result: {response}")
        for item in items:
            code = item.get("code")
            if code is None or code in SUCCESS_CODES:
                return
        raise DeviceException(f"MIoT action rejected: {response}")

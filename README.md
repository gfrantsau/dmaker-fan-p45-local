# Dmaker Fan P45 Local

A fully local Home Assistant custom integration for **Mijia Smart Tower Fan 2** (`dmaker.fan.p45`). It connects directly to the fan using its IP address and Xiaomi 32-character local token and does not use Xiaomi Cloud.

## Supported device model

`dmaker.fan.p45` / Mijia Smart Tower Fan 2.

The implementation is based on the device's MIoT profile and the exact local MIoT mappings used by `python-miio`, including the P45-specific Dmaker service.

## Exposed functionality

The main `fan` entity exposes power, 1–100% speed, Straight/Natural/Sleep preset modes, and horizontal oscillation.

Additional entities expose the native 1–4 fan level, the 0–480 minute off timer, real device-side timer remaining time, indicator light, notification sound, child lock, left/right movement controls, MIoT toggle-mode and loop-gear actions, write-only start-left/start-right controls, and the five Dmaker natural-wind string properties.

The off timer is read directly from the device every second. It is not simulated locally, so the remaining value survives a Home Assistant restart as long as the fan itself keeps the countdown state.

## MIoT mapping

| Function | MIoT |
| --- | --- |
| Power | SIID 2 / PIID 1 |
| Fan level 1–4 | SIID 2 / PIID 2 |
| Mode | SIID 2 / PIID 3 |
| Horizontal swing | SIID 2 / PIID 4 |
| Swing angle | SIID 2 / PIID 5 (30/60/90/120/150°) |
| Indicator light | SIID 4 / PIID 1 |
| Alarm | SIID 5 / PIID 1 |
| Child lock | SIID 7 / PIID 1 |
| Off timer / remaining countdown | SIID 3 / PIID 1 (0–480 min) |
| Stepless speed | SIID 8 / PIID 1 (1–100%) |
| Start left / right | SIID 8 / PIID 3 / 4 |
| Natural wind data | SIID 8 / PIID 5–9 |
| Toggle / left / right | SIID 2 / AIID 1–3 |
| Toggle mode / loop gear | SIID 8 / AIID 1–2 |

## Installation

Copy `custom_components/dmaker_fan_p45` into the Home Assistant `config/custom_components` directory, restart Home Assistant, then add **Dmaker Fan P45 Local** from Settings → Devices & services.

Enter the fan's IP address, its local 32-character token, and the required status polling interval (5–120 seconds, default 10 seconds).

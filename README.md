# [haito] aura

Flipper Zero app that shows the radio activity around you. A defensive RF hygiene scanner by [haito].

aura listens and displays. It shows where something is transmitting and how strong it is. It does not identify devices. The CC1101 and the NRF24 are used in receive mode only, and the WLAN module asks the ESP32's Marauder firmware for an access point scan. aura never jams, replays or connects to anything.

**Status:** v0.6, work in progress. The on-device interface is in German.

## Modules

| Menu entry | What you see | Radio used | Status |
| --- | --- | --- | --- |
| Sub-GHz 433/868 | Activity on seven fixed frequencies, relative to a noise floor the app learns by itself. Header shows `ruhig` (quiet) or `aktiv!`. | Internal CC1101 | Tested on a Flipper Zero |
| 2.4 GHz (NRF24) | Spectrum across 126 channels, 2400 to 2525 MHz, with markers for Wi-Fi channels 1, 6 and 11. | NRF24L01+ on the external SPI bus | Not working yet: the NRF24 on an AIO V1.4 board is not detected |
| Peilen (Sub-GHz) | Signal locator for one frequency: large level bar with peak hold, value in dBm, vibration that pulses faster as the signal gets stronger, optional tone that rises in pitch. | Internal CC1101 | Tested on a Flipper Zero |
| WLAN (ESP32) | List of access points with signal strength, up to 24 networks, six on screen. | ESP32 with Marauder firmware over UART | Tested on a Flipper Zero with an AIO V1.4 board: networks are found, but signal strength still shows 0 |
| Bluetooth LE | Placeholder | | Planned |
| Info | Version and short notice | | |

### Details

- **Sub-GHz frequencies:** 433.42, 433.92, 434.42, 434.775, 868.35, 868.95 and 869.85 MHz. A frequency is flagged as active when it rises more than 8 dB above its learned noise floor.
- **2.4 GHz:** uses the NRF24's received power detector, one bit per channel, and builds the bars from repeated sweeps. CE is expected on pin PB2.
- **Peilen:** Left and Right change the frequency, OK switches the tone on or off.
- **WLAN:** sends `scanap` to the Marauder firmware at 115200 baud, reads the `ESSID:` lines it returns, and sends `stopscan` on exit.

## Hardware

- Flipper Zero running [Momentum firmware](https://github.com/Next-Flip/Momentum-Firmware). Built against release `mntm-012` (target 7, API 87.1).
- For the 2.4 GHz and WLAN modules: an expansion board with an NRF24L01+ and an ESP32 running Marauder. Development uses an AIO V1.4 board.

The two Sub-GHz modules need no extra hardware.

## Build

The app is a regular external app (`.fap`) and builds with [ufbt](https://github.com/flipperdevices/flipperzero-ufbt) against the Momentum SDK.

```sh
pip install ufbt

# Momentum SDK for release mntm-012
curl -LO https://github.com/Next-Flip/Momentum-Firmware/releases/download/mntm-012/flipper-z-f7-sdk-mntm-012.zip
ufbt update --local=flipper-z-f7-sdk-mntm-012.zip --hw-target=f7

# in the project folder
ufbt
```

The result is `dist/haito_aura.fap`.

The firmware refuses apps built for an incompatible API version. If your Flipper runs a different Momentum release, use the SDK of that release.

## Install

Copy `haito_aura.fap` to `apps/Tools/` on the Flipper's SD card, with qFlipper, the Flipper mobile app or a card reader. Then start it under **Apps → Tools → [haito] aura**.

### Helper scripts

Two small Python scripts copy and check the app over USB. They need `pyserial` and install it on first run. Close qFlipper first, otherwise the USB port is busy.

- `auto_flash.py` watches `haito_aura.fap` in the project folder and writes it to `/ext/apps/Tools/` each time the file changes. Copy the fresh build there first: `cp dist/haito_aura.fap .`
- `check.py` shows whether the app is on the SD card and lists `apps/Tools`.

## Files

| File | Purpose |
| --- | --- |
| `application.fam` | App manifest: id `haito_aura`, name, version, icon |
| `haito_aura.c` | The whole app |
| `haito_aura.png` | App icon, 10 × 10 px |
| `auto_flash.py`, `check.py` | Helper scripts, see above |

## Roadmap

- Bluetooth LE module
- Fix NRF24 detection on the AIO V1.4 board
- Show Wi-Fi signal strength (the RSSI from Marauder is not read correctly yet)
- Log measurements to the SD card

## Responsible use

Use aura on your own premises and devices, or with the owner's permission. Radio and computer law differs from country to country. You are responsible for following the rules that apply where you use it.

## License

[MIT](LICENSE)

## About

Built by [Alain Szerdahelyi](https://alainsz.com) for [[haito]](https://haito.ch), Basel.

Flipper Zero is a trademark of Flipper Devices Inc. This project is not affiliated with Flipper Devices, the Momentum firmware or the Marauder project.

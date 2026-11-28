# Hello Fairy Universal BLE for Home Assistant

![Hello Fairy String Lights](string.jpg)

This is an independent, coexistence-safe fork of [nzrutman/hello_fairy_ble](https://github.com/nzrutman/hello_fairy_ble), evolving into a multi-device Hello Fairy Bluetooth integration. Current proven controls originate from the upstream integration; support for additional hardware profiles is being developed. The original remains installable alongside this fork.

## Features

- **ConfigFlow**: Automatically detect Hello Fairy bluetooth string lights.
- **Full RGB Color Control**: Set any color using RGB values
- **Brightness Control**: Adjust brightness from 0-100%
- **Effect Support**: Listed 14 of my favorites of the ~58 effects options
- **Remote Status**: Automatically syncs with device state changes from remote control. Hopefully.

## Supported Devices

Currently detected devices include the upstream `Hello Fairy-*` name pattern, the standard advertised Hello Fairy GATT service, and controllers with the MAC-derived advertised service UUID, such as Curtain Lights `BE:29:71:00:13:2A`. MAC-derived UUID discovery is available through **Add Integration** (manual flow), not automatic background discovery. Discovery does not prove full device/protocol compatibility. Unsupported devices retain conservative capabilities.

## Requirements

Version 2.1 requires Home Assistant **2026.9.3 or newer**, for both string lights and curtains.

These lights are controlled via Bluetooth Low Energy. Your Home Assistance instance needs a way to send Bluetooth signals. See the [Bluetooth integration](https://www.home-assistant.io/integrations/bluetooth/).

## Installation

### 1. Install

Choose one of the following methods to install the integration:

A. Install via HACS (Recommended)
   - Open Home Assistant and click on **HACS** in the sidebar.
   - Add `https://github.com/immortalserg/hello_fairy_ble` as a **custom repository** of type **Integration**.
   - Select **Hello Fairy Universal BLE** and click **Download**.
   - This installs the distinct `hello_fairy_universal` domain; do not overwrite the upstream installation.

B. Install manually
   - Copy the `custom_components/hello_fairy_universal` folder to your Home Assistant `config/custom_components/` directory

### 2. Configure
   - **Restart Home Assistant**.
   - After restarting, navigate to **Settings > Devices & Services**.
   - Click **"Add Integration"**, find **"Hello Fairy Universal BLE"**, and follow the prompts.

The integration uses [Bluetooth discovery](https://www.home-assistant.io/integrations/bluetooth/) to automatically find Hello Fairy devices within Bluetooth range.

## Coexistence with the original Hello Fairy integration

**Both integrations can be installed together in one Home Assistant instance.**

| Resource | Original (nzrutman) | Universal fork |
|---|---|---|
| Domain | `hello_fairy_ble` | `hello_fairy_universal` |
| Python integration folder | `custom_components/hello_fairy_ble` | `custom_components/hello_fairy_universal` |
| Services/actions | `hello_fairy_ble.*` | `hello_fairy_universal.*` |
| Curtain Studio URL | `/hello-fairy-studio` | `/hello-fairy-universal-studio` |
| Static frontend URL | `/hello_fairy_ble_static` | `/hello_fairy_universal_static` |
| WebSocket namespace | `hello_fairy_ble/studio/*` | `hello_fairy_universal/studio/*` |
| Saved designs | Separate HA storage namespace | Separate HA storage namespace |

**One physical Bluetooth controller must belong to one integration only.**
The fork filters out devices registered in the original integration and refuses to
start if the original already owns the same MAC address. Since upstream cannot be
changed from this repository, **do not add a controller already managed by this
fork to the original integration afterwards**. BLE ownership cannot be arbitrated
across independent integrations; trying to control the same MAC twice causes
transport conflicts. Other devices can be assigned freely between integrations.

**Migration note:** existing original entities and configuration are deliberately
not migrated or removed. If you want to move one device, remove that device from
the original integration first, then add it through the Universal integration.
Old `hello_fairy_ble.*` automations must be pointed at the new
`hello_fairy_universal.*` services as appropriate. Studio design libraries
remain separate by default.

See [UNIVERSAL_DEVICES.md](UNIVERSAL_DEVICES.md) for the current discovery scope
and feature-safety limitations.

## Usage

Once configured, your Hello Fairy lights will appear as a light entity in Home Assistant with the following capabilities:

- **On/Off Control**: Turn lights on and off
- **RGB Color**: Set custom colors using the color picker
- **Brightness**: Adjust brightness with the brightness slider
- **Effects**: Choose from 14 built-in effects in the effect dropdown
- **Preset**: There is also a separate numerical control to select any of the full range of effects by number
- **Refresh status**: A diagnostic button entity (and `hello_fairy_universal.refresh_status` action) lets you explicitly request current device status (`AA 01 00 AB`) without startup or background polling

### Available Effects

The integration includes the following preset effects in the light effects dropdown. You can also use the separate 'preset' control to select any of the other presets.

- Blue White Dissolve
- Blue Sparkle
- White Sparkle
- Blue with Pink Sparkle
- Fireworks
- Xmas
- Candy Cane
- Halloween
- Red Gold
- July 4th
- Valentine
- St. Patrick
- May Day
- Snow Day

***

# Technical Implementation

The original integration and its protocol implementation were developed by [nzrutman](https://github.com/nzrutman/hello_fairy_ble), following the [ESPHome protocol project](https://community.home-assistant.io/t/control-hello-fairy-ble-string-lights-with-esphome/818595). This fork retains that attribution and adds independent installation, broader BLE discovery, and a conservative device-profile registry.

### Protocol Details

- **Service UUID**: `49535343-fe7d-4ae5-8fa9-9fafd205e455`
- **Command UUID**: `49535343-8841-43f4-a8d4-ecbe34729bb3`
- **Notify UUID**: `49535343-1E4D-4BD9-BA61-23C647249616`

### Command Format

Commands use the following structure:

- `0xAA` (prefix) + command type + length + data + checksum

### Power Commands

- **On**: `AA 02 01 01 AE`
- **Off**: `AA 02 01 00 AD`

### Color Commands

- **HSV Color**: `AA 03 07 01 HHHH SSSS VVVV CC`
  - H: Hue (0-359 degrees, 2 bytes)
  - S: Saturation (0-1000, 2 bytes)
  - V: Value/Brightness (0-1000, 2 bytes)
  - CC: Checksum

### Preset Commands

- **Effect**: `AA 03 04 02 PP VVVV CC`
  - PP: Preset number (1-58)
  - VVVV: Brightness (0-1000, 2 bytes)
  - CC: Checksum

### Status Notifications

The device sends status updates via BLE notifications when state changes from the remote. You can also explicitly request current device state using the diagnostic **Refresh status** button entity, the `hello_fairy_universal.refresh_status` action, or **Read device status** in Curtain Studio (command `01`); reported fields depend on the device profile.

- Power state (byte 6): `00` = off, `01` = on
- Mode (byte 7): `01` = color mode, `02` = preset mode
- Color data (bytes 8-13): HSV values when in color mode
- Preset data (bytes 8-10): Preset number and brightness when in preset mode

## Version 2.1: Curtain Studio, direct BlueZ MTU support and light/sync fixes

Version 2.1 builds on the Curtain Studio release for supported 400-LED, 20×20 curtains while keeping all string-light controls available. Other lights may appear in Studio, and their reported device profile is shown in **Device status & last sent**, while unsupported DIY operations remain safely blocked without disabling ordinary controls.

Studio provides image import, painting, patterns, text, saved designs, multi-curtain layouts, playlists, favorites, clock/message displays, orientation corrections and library backup/import. Supported curtains can use native two-picture animation, movement, speed and brightness. Additional native music, clock, countdown and schedule controls require the documented device profile and capability checks.

### Installation and compatibility

Version 2.1 requires Home Assistant **2026.9.3 or newer**. Install the complete `custom_components/hello_fairy_universal` folder alongside the original `custom_components/hello_fairy_ble` directory, restart HA and refresh the browser. The two integrations have separate config entries: add devices to Universal separately. No automatic migration occurs. Open **Curtain Studio** in the sidebar as an administrator; the header should show **2.1.0**.

DIY uploads require verified ATT MTU ≥245 and at least 242 bytes per write. Both ESPHome Bluetooth proxies (the tested ESPHome 2026.9.1 proxy reported MTU 512 and capacity 509) and direct local Linux BlueZ adapters (via lazy MTU acquisition) are supported. When multiple curtains/lights are configured, the integration shares BLE connection slots automatically (keeping at most 2 active connections open and evicting the least-recently-used idle device before connecting another) so 4+ devices can share a single 3-slot ESPHome ESP32 proxy. The integration reproduces the captured Android six-packet transfer and refuses unsupported capacity; it does not probe oversized writes or fall back to many tiny image packets. Standard light controls remain available when DIY is unsupported.

Commands are serialized. Connection setup uses bounded retries, but uncertain writes and partial image transfers are not replayed. A valid manual request stops background Studio playback; invalid payloads or missing targets leave that playback running. On failure, check the lights before deliberately sending again.

### Guides and limits

See [STUDIO_GUIDE.md](STUDIO_GUIDE.md) for all controls, automation actions and backups, [PROTOCOL.md](PROTOCOL.md) and [NATIVE_EVIDENCE.md](NATIVE_EVIDENCE.md) for protocol evidence, and [VALIDATION.md](VALIDATION.md) for tests and hardware reports.

Device reports are separate from upload history and local previews. Full pixel readback and synchronized cross-curtain movement are unproven. Native font uploads, extra device storage, true firmware pause and scene loops remain unavailable. Native schedules use a fixed offset and need review after timezone/DST changes. These limits do not affect the ordinary string-light controls.

For troubleshooting, close the phone app if it holds the Bluetooth connection and use the debug logging configuration below. If Studio is missing, check that HA loaded the integration and that the account is an administrator. For rollback, uninstall this fork's `hello_fairy_universal` integration and restart HA; do not delete or replace the upstream integration.

## Troubleshooting

### Device Not Discovered

1. Ensure the Hello Fairy lights are powered on and *not already connected to your phone app*
2. Try power cycling the Hello Fairy lights
3. Check that Bluetooth is enabled on your Home Assistant host or Bluetooth proxies
4. Verify the device name starts with "Hello Fairy-" (in the logs)
5. Try turning on logging and restarting Home Assistant:

```console
logger:
  default: warn
  logs:
    custom_components.hello_fairy_ble: debug
    #   for even more debug info, turn on
    # bleak: debug
    # homeassistant.components.bluetooth: debug
```

### Effect Not Working

1. Make sure the device is turned on before applying effects
2. Some effects may take a moment to activate
3. Try switching between color mode and effect mode

## Contributing

This fork builds on the original [nzrutman/hello_fairy_ble](https://github.com/nzrutman/hello_fairy_ble) and its [ESPHome research](https://community.home-assistant.io/t/control-hello-fairy-ble-string-lights-with-esphome). Contributions and device-specific evidence are welcome.

## License

This project is provided as-is for personal use. Please respect the original device manufacturer's terms of service.

## Лицензия

Данный проект предоставляется «как есть» для личного использования. Пожалуйста, соблюдайте условия обслуживания производителя оригинального устройства.

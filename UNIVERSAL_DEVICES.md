# Universal Hello Fairy discovery, product profiles and coexistence

This fork aims to support multiple Hello Fairy controller families without
changing the existing 2.1.0 Curtain Studio BLE write protocol.

## Discovery

The integration accepts three independent signatures:

1. Legacy Bluetooth local names beginning with `Hello Fairy-`.
2. The standard GATT service `49535343-fe7d-4ae5-8fa9-9fafd205e455`.
3. A MAC-derived advertised service: `49535343-XXXX-XXXX-XXXX-9fafd205e455`,
   **only** when the 12 hex digits exactly match the device's six-byte BLE
   address. An example is
   `BE:29:71:00:13:2A` /
   `49535343-be29-7100-132a-9fafd205e455`.

The last form is recognized in user-initiated discovery. Automatic background
discovery for arbitrarily derived UUIDs is **not** implemented: Home Assistant's
manifest Bluetooth matchers need a static pattern. The standard service has
been added to automatic discovery; legacy name discovery is unchanged.

## Profiles and safety

`profiles.py` is a conservative initial product registry. PID `25025`
with consistent 20×20 telemetry is classified as curtain. Missing or unknown
PID remains generic. This does **not** enable DIY/native commands. Existing
runtime checks (including firmware) remain authoritative.

The first PR intentionally does not guess scenes, timer formats, or support
for LED strips, nets, trees, or other products. These require APK evidence
and hardware validation.

Diagnostics expose the resolved family without triggering BLE operations.
No firmware writes are added.

## Verification

```sh
python -m unittest discover -s tests/unit -v
```

Next milestones: confirm product metadata and scene tables from the supplied
Android APK, expand the registry with evidence, then expose dynamic entities
per confirmed feature.

## Independent installation

This fork deliberately uses the Home Assistant domain `hello_fairy_universal`,
while the original project keeps `hello_fairy_ble`. Their Python folders,
service names, WebSocket message types, sidebar URLs, HTTP static paths,
frontend custom elements, library storage keys and BLE connection pools are
independent. They may be installed together using HACS custom repositories.

**Do not add the same Bluetooth MAC address to both integrations.** The fork
blocks discovery, initial setup and restart when the original integration
already owns the address. It cannot modify or constrain upstream code, so
users must also avoid subsequently assigning Universal-owned devices to
original. This distinction matters because simultaneous BLE GATT commands to
one controller can conflict even when Home Assistant entities have distinct
namespaces.

The fork does not migrate previously configured original integration devices,
entities or stored designs automatically. Original controls continue working
under their original domain.

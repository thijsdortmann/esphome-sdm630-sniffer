# esphome-sdm630-sniffer

Read an Eastron SDM630 energy meter that an inverter is already polling.

Modbus RTU allows only one master, so once an inverter uses the meter you can't
poll it yourself. This ESPHome config listens to the traffic between the two and
publishes the values to Home Assistant. It never sends anything on the bus.

It is a single YAML file. There is no custom component, only ESPHome's own
[`modbus`](https://esphome.io/components/modbus/) and
[`modbus_monitor`](https://esphome.io/components/modbus_monitor/).

I use it with a Growatt TL3-XH inverter and a LilyGO T-PoE-Pro.

## Sensors

- Voltage, current and power per phase
- Signed current per phase (negative = export)
- Total power
- Import and export energy

You only get values that your inverter asks the meter for.

## Requirements

- ESPHome 2026.11 or newer
- An ESP32 with an RS485 transceiver
- An SDM630 with a master that polls it using function code 0x04

## Wiring

Connect A and B of the transceiver in parallel with the existing A and B lines.
Keep the stub short. If your board has a termination resistor and the bus is
already terminated, switch it off.

The meter sits on mains voltage. Turn the power off before you open the panel.

## Setup

1. Copy [`sdm630-sniffer.yaml`](sdm630-sniffer.yaml) to your ESPHome folder.
2. Set `meter_address` and the baud rate to match your meter.
3. For another board, change the `esp32`, `ethernet` (or `wifi`) and `uart` pins.
4. Add your own `api` encryption key and `ota` password.
5. Flash it.

The T-PoE-Pro switches its transceiver to sending by itself, so the config sets
`tx_pin` to keep that line idle. If your transceiver has a DE/RE pin, tie it low
and leave out `tx_pin`.

### Adding a value

Add a line to the lambda and a matching sensor. For the frequency:

```yaml
        publish(id(frequency), read(0x0046));
```

```yaml
  - platform: template
    id: frequency
    name: "Frequency"
    update_interval: never
    unit_of_measurement: Hz
    accuracy_decimals: 2
    device_class: frequency
    state_class: measurement
```

Some other registers:

| Register | Value |
| --- | --- |
| `0x0012`, `0x0014`, `0x0016` | Apparent power L1, L2, L3 (VA) |
| `0x0018`, `0x001A`, `0x001C` | Reactive power L1, L2, L3 (var) |
| `0x001E`, `0x0020`, `0x0022` | Power factor L1, L2, L3 |
| `0x0038`, `0x003C`, `0x003E` | Total apparent power, reactive power, power factor |
| `0x0046` | Frequency (Hz) |
| `0x00C8`, `0x00CA`, `0x00CC` | Voltage L1-L2, L2-L3, L3-L1 |
| `0x0156`, `0x0158` | Total active energy (kWh), total reactive energy (kvarh) |

## No values?

Set the logger level to `VERBOSE`. `modbus` then logs the requests and replies it
sees. If there are none, swap A and B and check the baud rate and parity.

## Case

![Case](case/preview.png)

[`case/`](case/) has a printable case for the T-PoE-Pro that screws onto a wooden
board. Print `base.stl`, `lid.stl` and `plate.stl`. For the black text on the plate,
change filament at 1.2 mm. The board is held by M2.5 x 6 self-tapping screws, the
base by 4 mm countersunk wood screws. Two short bits of 1.75 mm filament line up
the plate with the lid.

To change it, edit `case.py` (set `FONT` to a bold font on your system) and run:

```sh
uv run --with cadquery python case.py
```

## License

GPLv3, see [`LICENSE`](LICENSE).

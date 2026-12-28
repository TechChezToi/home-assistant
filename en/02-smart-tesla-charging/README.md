# Episode 02 — Smarter Tesla charging with Home Assistant

The car is plugged in when you get home. Home Assistant chooses a start that prioritizes the cheapest period and uses the surrounding ordinary off-peak hours when necessary. A **Forced charging** toggle allows a deliberate one-off override. This is a generic adaptation of a real use case, not a copy of a person's installation.

**U.S. viewers: start with [U.S. tariff notes](US-TARIFF-NOTES.md)** before copying the times from the video. The whole 11 p.m.–7 a.m. window on Georgia Power Overnight Advantage is the lowest tier: use `georgia-power-overnight-demo.yaml`, with extra-cheap priority disabled. The main YAML matches the illustrative three-tier schedule used in the film. The Georgia YAML is an alternative, not a second automation; never enable both.

**Scope:** one contiguous overnight off-peak period crossing midnight, optionally containing a cheaper block after midnight. The example uses 23:00–07:00, with super off-peak 02:00–06:00. Your contractual hours may differ. Split windows and dynamic tariffs require a different algorithm. Do not layer this on top of another charging automation.

## 1. Configure the vehicle in Tesla's app

- Select your vehicle at the charging location. Set a charge limit appropriate to Tesla's recommendation for your battery and the next journey. The automation only reads this limit. 75% and 80% in the tutorial are examples, not universal targets.
- Keep charging current within the approved limits of the vehicle, charger and electrical installation. Never increase current just to make a deadline. Use a qualified electrician for new work.
- In **Schedule > Home (or current location while parked) > Charge**, set End by 07:00 and repeat daily. Labels vary with firmware and app versions. With only an end time set, Tesla may choose an earlier or immediate start. If appropriate, also test Start at 23:00; Tesla may then start at 23:00 and HA will try to defer it until the calculated time. **Test both the native schedule and HA together**. Manual commands can override the native schedule, charger restrictions can take priority, and software cannot guarantee a stop after a communication failure. If a strict independent charger time limit is required, verify that it actually applies; it may prevent forced charging too.
- If a charger has its own schedule, check compatibility while leaving the electrical protections unchanged. Do not control EV charging by plugging a standard mains socket into a smart plug.
- Test in person near the car at home. Confirm actual starting and stopping in the Tesla app/vehicle. Disable HA control if telemetry is stale or the vehicle is moving. `home` and a cable state alone do not prove fresh telemetry.

## 2. Connect Home Assistant

Use **Tesla Fleet** for commands with appropriate vehicle, location and command permissions. Settings > Devices & services > Add integration > Tesla Fleet. Follow the current official requirements: Tesla developer app, OAuth redirect, client ID and secret, region, HTTPS-hosted public key and adding the virtual key in the Tesla app if required. Never share keys, VINs, account tokens or private URLs. Review the current Tesla API terms and costs; do not increase polling for this tutorial. TeslaMate is optional telemetry, not a replacement for Tesla Fleet commands.

Find your actual entity IDs in Settings > Entities or Developer Tools > States. The fictional IDs in the provided code are retained consistently (their suffixes are French):

| Example ID | Meaning |
| --- | --- |
| `sensor.tesla_exemple_batterie` | Battery level (%) |
| `number.tesla_exemple_limite` | Tesla charge limit |
| `binary_sensor.tesla_exemple_cable` | Plugged in (on/off) |
| `device_tracker.tesla_exemple` | Verify state of your home zone, not its address |
| `switch.tesla_exemple_charge` | Tesla charging switch (on/off) |

IDs and states vary; verify locally. An unavailable switch cannot receive a command, and cloud synchronization can be delayed, especially when the car sleeps. Check traces and the Tesla app, not just the command sent. The automation does not systematically wake the car.

## 3. Create three helpers

Settings > Devices & services > Helpers > Create helper:

1. Toggle, `input_boolean.tesla_recharge_forcee`: **Forced charging**, initially off.
2. Toggle, `input_boolean.tesla_session_auto`: **Automatic session**, initially off. Internal state; do not toggle manually.
3. Number, `input_number.tesla_vitesse_points_heure`: **Estimated Tesla rate (percentage points/h)**, min 0.1, max 30, step 0.1. Example: 5 points per hour measured in a 16 A scenario. Measure your own battery-percentage change over a known duration with a stable current. Temperature, phases, current and other conditions affect the rate. Update the estimate if necessary; never increase current to meet a deadline. No fixed battery capacity is assumed.

## 4. Create the automation

Settings > Automations & scenes > Create > Create new automation > three-dot menu > Edit in YAML. Paste **01-automatisation-recharge.yaml** for the three-tier example, or **georgia-power-overnight-demo.yaml** for the single overnight Georgia example. Keep the newly created automation disabled until you have completed simulation and verified local states, tariffs, and vehicle settings. Replace ALL fictional IDs and the `home` state if your tracker uses a different zone. Adapt `hc_debut`, `hc_fin`, `super_debut`, `super_fin` and the three timed triggers. Use `priorite_super: false` for an ordinary off-peak tariff. Do not enable until you test locally. For an immediate stop, disable the HA automation and stop charging in the Tesla app if necessary.

Calculation: **duration = (target − current) / rate**. For this example, **start = max(23:00, min(02:00, 07:00 − duration))**. Automatic mode stops at the end of the window. At 5 points/h:
- 65→75%: 2 h, start 02:00.
- 50→80%: 6 h, start 01:00.
- 25→80%: 11 h, start 23:00. Target is not achievable in 8 h; auto mode stops at 07:00.

The calculation uses elapsed seconds for daylight-saving changes, but confirm your tariff's actual rules. An ongoing automatic session does not stop merely due to a revised estimate. A native charge that starts too early can be stopped if HA has valid states. Effective starting and stopping are still controlled by the vehicle and commands may fail or be delayed. No new automatic start if battery data is unavailable. A known charge outside off-peak can be stopped when home, cable and command state are confirmed. Unavailable/inconsistent states are never converted to zero percent.

## 5. Dashboard and forced charging

Add a manual dashboard card. Paste **02-carte-dashboard-EN.yaml**, the same card with English display labels, replacing the same entity IDs. The override requests immediate charging only when home and plugged in, with available states and commands. It never changes the charge limit or current. Out-of-window charging may cost more. Switch override off to return to the tariff plan immediately. The override is also cleared on unplugging, when home is no longer confirmed, at the target, or on HA restart. If Tesla commands fail, verify and act in the Tesla app. Do not leave an override active inadvertently. Never bypass charger protections.

## 6. Reproducible tests

The original three-tier automation recorded 31 passing tests in Home Assistant Core 2026.12.3 (Python 3.14.11) using simulated telemetry and commands. The automation and original test files are byte-identical; the historical result is provided in resultats-tests.json. These native tests were not rerun for this US packaging pass. Georgia is a separate configuration variant: its pure Python schedule/date and YAML shape checks were rerun, not the native Home Assistant engine. No real Tesla requests or live integration tests were made. Timed triggers and simulated states were included. **03-config-demo.yaml** is for an isolated test lab; do not copy it into a live configuration. Use the helper UI described above.

```bash
uv python install 3.14.11
uv venv --python 3.14.11 .venv
uv pip install --python .venv/bin/python 'homeassistant==2026.12.3' 'pytest-homeassistant==2026.12.3' 'habluetooth==7.2.1'
.venv/bin/python -m pytest -q
```

This is not a guarantee of savings, physical charging or API reliability. Always test your own setup and tariff.

### Georgia schedule and daylight-saving check (standalone)

Run in a local Python environment with PyYAML installed:

```bash
python tests/check_georgia.py
```

The script checks time eligibility, elapsed hours including DST, and estimated duration. It does not evaluate Home Assistant Jinja or vehicle commands. Confirm the applicable utility tariff rules around DST before enabling.

## Official sources
- [Tesla Model Y schedule](https://www.tesla.com/ownersmanual/2020_2024_modely/en_us/GUID-76995CEC-6402-4BFF-99FA-CEFA36E64A19.html)
- [Tesla charging instructions](https://www.tesla.com/ownersmanual/modely/en_us/GUID-BEE08D47-0CE0-4BDD-83F2-9854FB3D578F.html)
- [Tesla App and Wall Connector](https://www.tesla.com/support/charging/home-charging)
- [Tesla Fleet for Home Assistant](https://www.home-assistant.io/integrations/tesla_fleet/)
- [Home Assistant automation YAML](https://www.home-assistant.io/docs/automation/yaml/)
- [Home Assistant entities card](https://www.home-assistant.io/dashboards/entities/)
- [Georgia Power Overnight Advantage](https://www.georgiapower.com/residential/rate-plans/overnight-advantage.html)
- [PG&E Home Charging EV2-A](https://www.pge.com/en/account/rate-plans/electric-vehicles.html)
- [SDG&E Total Electric Rates](https://www.sdge.com/total-electric-rates)
- [Con Edison EV rate choices](https://www.coned.com/en/our-energy-future/electric-vehicles/electric-vehicles-and-your-bill)

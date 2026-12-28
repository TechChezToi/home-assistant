# HomeTech Unpacked — Dashboard overview: your home at a glance

This example accompanies the dashboard discovery video. It shows the **everyday uses** first, before explaining how to build each part in Home Assistant.

## Try the interactive demo

1. Download this complete folder, including its assets subfolder.
2. Open a terminal in the folder. If Python 3 is installed, run:

   ```sh
   python3 -m http.server 8765 --bind 127.0.0.1
   ```

3. Open http://127.0.0.1:8765/demo.html in your browser. The server is restricted to your local machine; do not expose it on the internet. Stop it with Ctrl+C.

On Windows, use py -3 instead of python3 if necessary. No account, API key, Home Assistant server or browser extension is needed. The demo uses only these local resources. The camera loop is a small, silent local video; if your browser blocks autoplay, allow local playback or try another compatible browser.

## Things to try

| Use case | Demo |
|---|---|
| Tablet overview | Fictional weather, agenda, presence, waste collection, access and equipment. |
| Interactive home | Tap a floor, switch a fictional light on/off, return home and watch the count and illustrated floor change. |
| Alerts | Simulate an open refrigerator; the alert appears and clears when the fictional door is closed. |
| Energy | Increase solar power in the Energy page; the simplified example keeps the 800 W load balanced with grid supply. |
| Heating | Choose a profile or toggle an exception; no actual thermostat is controlled. |
| Music | Choose a zone and simulate play/pause and volume; no track or music is played. |
| Security | See the simulated camera animation; simulating an unavailable camera stops the player. Unavailable never means secure. |
| Mobile | Reduce your browser width; the sections reflow, you can scroll and use the bottom navigation. |

## Important: this is not an installable Home Assistant card

The HTML is a **standalone interactive interface** driven by fictional JavaScript state. It is not the native Home Assistant frontend, a production configuration export, or code intended to control real devices. There is no real feed, location, person, license plate, calendar, or installation identifier. The camera is an animation of a fictional scene. Presence avatars do not depict actual people.

Never disclose private surveillance footage or presence data in public demonstration dashboards. Do not connect these example buttons to physical devices. For an actual dashboard, start in a separate test view and adapt entities, permissions and hardware to your own installation.

## Validation

With Node.js 18 or later:

```sh
node test-demo.mjs
```

This dependency-free test executes the JavaScript in a simulated environment: six avatars, sixteen possible house illustration states, alert display/clear, floor navigation, light aggregation, energy balance, profile/exception, simulated music controls, unavailable camera stopping its player, mobile markup, exact asset list, and absence of external API calls or remote URLs in the code. It does not validate any actual installation.

This version was also run in Chromium 158 at a 1280 × 800 viewport and a 390 × 844 mobile viewport. Interactions and scrolling were tested with fictional data. This does not measure Home Assistant latency or prove hardware behaviour.

## Next in the series

The discovery video covers the overall experience. Separate tutorials covering dashboard installation and the interactive floor-by-floor house are being prepared. We will add their links only when they are actually available.

Meanwhile, the official documentation is a good starting point:
- [Home Assistant dashboards](https://www.home-assistant.io/dashboards/)
- [Tile cards](https://www.home-assistant.io/dashboards/tile/)
- [Dashboard actions](https://www.home-assistant.io/dashboards/actions/)
- [Template entities](https://www.home-assistant.io/integrations/template/)
- [Custom cards — developer guide](https://contributors.home-assistant.io/frontend/custom-ui/card/)

Independent channel, not affiliated with Home Assistant or Music Assistant. See NOTICE.md for artwork provenance and rights information.

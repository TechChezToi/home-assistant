# HomePods + Sonos in one Home Assistant dashboard
**HomeTech Unpacked — companion kit, English**  
Version checkpoint: 29 December 2026; Music Assistant 2.11 documentation and Home Assistant 2026.12 documentation.

## What this builds
- A Home Assistant dashboard with one native media-control card per listening room.
- A HomePod stereo pair configured in Apple Home and selected as one logical room in Music Assistant when supported.
- An optional Sonos in another room, and a compatible Music Assistant group only if you want the same audio throughout both rooms.
- A one-tap playlist script whose destination and media URI you choose.

The example uses `media_player.office` and `media_player.kitchen`. These are **placeholders**. Replace them with actual Music Assistant entities; no account or real equipment has been linked or tested by this kit. The sample playlist URI must also be replaced.

## 1. Stereo pair (Apple Home)
Use two matching compatible HomePod models in the same room in Apple Home. Tap a HomePod, Settings, **Create Stereo Pair**, then follow the prompts. Check channel assignments in the pair's audio settings. The current [Music Assistant AirPlay guide](https://www.music-assistant.io/player-support/airplay/) describes a correctly detected pair as one stereo player named after its room. If that does not happen, verify your Apple Home setup and installed Music Assistant version; the older [discussion #5253](https://github.com/orgs/music-assistant/discussions/5253) illustrates that earlier releases could expose two separate players. It is not proof of a fault in today's release. Apple TV home-theater configurations may appear as the Apple TV room instead; consult the same guide before grouping speakers.

## 2. Music Assistant and local network
Use the official [installation guide](https://www.music-assistant.io/installation/) for your HA Operating System app or supported standalone installation. Start Music Assistant and open its web app. Connect a music source you already have permission to use. Check Settings → Players → Player support for AirPlay and Sonos, and follow any device pairing prompt in the player settings. The 2.11 [Marketplace](https://www.music-assistant.io/blog/2026/12/16/music-assistant-2-11/) is also useful to discover available providers.

Start on the same supported local network; multicast discovery and direct player-to-server connectivity matter. Consult the [networking guide](https://www.music-assistant.io/faq/networking/) for VLANs. Do not expose a server to the internet or weaken network and access controls to make local discovery work. A Sonos speaker must support the relevant output protocol to join an AirPlay group. Check [Sonos support](https://www.music-assistant.io/player-support/sonos/) for compatibility; it documents how Music Assistant chooses Sonos or AirPlay output.

## 3. Home Assistant integration and dashboard
After the MA server is running, add the official integration under Settings → Devices & services → Add integration → Music Assistant. Follow the connection flow, and find the **Music Assistant-provided media player entities** for your rooms. Avoid using both a standalone HomeKit/HA player and the MA player for the same room in a single action. A single room card should point to one intended destination.

Create a new dashboard view named Music. In edit mode, Add card → Media control → choose the room entity. Repeat for the second room. Alternatively use [dashboard-media-cards.yaml](yaml/dashboard-media-cards.yaml) in the card YAML editor. Confirm pause/play and volume on each room while physically present, at low volume.

## 4. Optional playlist button
Create a script from Settings → Automations & scenes → Scripts → Create script, then insert [office-playlist-script.yaml](yaml/office-playlist-script.yaml) using the script's YAML editor. Replace the sample entity ID and replace the example playlist URI with the real URI returned by Music Assistant's [Get library items](https://www.home-assistant.io/actions/music_assistant.get_library/) or [Search](https://www.home-assistant.io/integrations/music_assistant/) action. The script's guard stops playback if the placeholder is still present or the target player is unknown or unavailable. Use `enqueue: replace` only if you deliberately want to replace the current queue. Choose `add` for appending, or remove this option to follow provider/default behavior; see the [Play media action](https://www.home-assistant.io/actions/music_assistant.play_media/).

After saving the script, verify the entity ID in HA and replace the script ID in [playlist-button.yaml](yaml/playlist-button.yaml). This button calls the helper script; a confirmation is shown to avoid unexpected playback. Test a single room at low volume using content that you have permission to play. No actual provider URI or credentials are provided.

## 5. What to do when playback is wrong
Use the manual [checklist](docs/TROUBLESHOOTING.md). Don't assume a version or network setting fixes every sync problem. Establish a baseline with one room first, change one setting at a time, and restore it if it makes matters worse. Use the vendor docs and logs; make any production changes intentionally.

## Sources
- Apple stereo instructions: <https://support.apple.com/guide/homepod/set-up-a-homepod-stereo-pair-apd1ed62a52a/homepod>
- AirPlay player: <https://www.music-assistant.io/player-support/airplay/>
- Sonos player: <https://www.music-assistant.io/player-support/sonos/>
- Music Assistant 2.11 release: <https://www.music-assistant.io/blog/2026/12/16/music-assistant-2-11/>
- HA integration: <https://www.home-assistant.io/integrations/music_assistant/>
- Native media-control card: <https://www.home-assistant.io/dashboards/media-control/>
- MA play action: <https://www.home-assistant.io/actions/music_assistant.play_media/>
- Network: <https://www.music-assistant.io/faq/networking/>

No commercial partnership is implied. Apple, HomePod, Sonos, and Home Assistant are their respective owners' names. The rendered tutorial includes a single illustrative generated room image, official documentation screenshots and locally captured native HA interface with state-only example players. No actual physical playback, Apple pairing, Sonos discovery, or sound-sync results were recorded.

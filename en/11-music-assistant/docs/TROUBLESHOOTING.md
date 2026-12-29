# Diagnose room playback without guesswork

| Symptom | First check | Next safe diagnostic |
|:--|:--|:--|
| Two HomePods instead of one Office | Pair is actually set up in Apple Home and matching models, not just grouped output | Check installed MA version against current AirPlay docs. A pair differed in older releases (discussion #5253); do not create a second duplicate group |
| AirPlay player requires pairing | MA player's setup prompt | Follow the displayed pairing steps. Keep your home's access policy appropriate and do not weaken speaker access for a tutorial |
| Sonos missing | Power state, MA provider, supported model | Test discovery locally and ensure direct server reachability |
| Single room works; combined group drops out or echoes | Exactly one intended player per room; group uses compatible output | Test one physical room then another then both. Read protocol-specific docs before changing any setting |
| UI playing, but room silent | Power/volume/mute; separate playback source; source provider access | Test one player with authorized content at low volume. Note exact version and timestamps |
| Device intentionally powered off | A known switched outlet or expected absence | Do not treat this as malfunction; verify once plugged back in |
| Device unexpectedly unavailable | Power, Wi-Fi reachability, player/provider logs | Investigate sustained loss; never assume a power-off event is accidental |
| Latency persists | Check source and topology before tuning | Keep automatic AirPlay streaming mode as starting point, follow current docs for actual supported protocol options and timing fields. Change one value, measure, revert if worse; no universal offset or fix promised |

## Reproducible physical verification by the homeowner
1. Pair the two compatible HomePods in Apple Home; check left/right.
2. Select the one logical stereo player in MA, choose authorized music at 10–20% volume and listen in the room.
3. Stop and repeat on the Sonos alone.
4. Only group if the speakers support compatible grouping. Confirm actual audible synchronization and separate controls.
5. On HA, use the media player from the MA integration in each card. Check commanded state versus heard output; they are not the same proof.
6. Only after one route works, add playlist button and other automations. Maintain a rollback.
7. For unresolved discrepancies, preserve problem timestamps, version, player models and non-sensitive logs. Do not share passwords, API keys, tokens, household names or public IP addresses.

References: [AirPlay](https://www.music-assistant.io/player-support/airplay/), [Sonos](https://www.music-assistant.io/player-support/sonos/), [Networking](https://www.music-assistant.io/faq/networking/), [HA Integration](https://www.home-assistant.io/integrations/music_assistant/).

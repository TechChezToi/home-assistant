# Smart home at a glance: illuminate your house floor by floor
HomeTech Unpacked. A four-storey house illustration that changes when the corresponding floors have lights on. The dashboard uses Home Assistant's built-in Picture Elements card and Template integration; it does not depend on custom cards.

## Install on your own Home Assistant
1. Open Settings → Devices & services → Entities. Find the entity IDs of your actual lights. Replace each example `light.*` ID consistently in `packages/house_lights.yaml` and the detail views in `dashboard.yaml`. Do not count a group and its constituent bulbs twice. Keep all six sample identifiers out of the installation unless they match your own lights.
2. Back up your configuration. If needed, merge the following under your existing `homeassistant:` block, rather than adding a second block:
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
   Copy `packages/house_lights.yaml` to your config's packages folder, and the `www/tct-house/` folder to `www/`. Home Assistant serves /local files without authentication, so do not put a real floor plan, personal photos or other private information there.
3. In Developer tools → YAML (or Settings → Tools on versions where this has moved), check the configuration. If valid, reload Template entities if supported or restart when appropriate. In States, verify both `sensor.tct_house_mask` and `sensor.tct_house_unknown`; adjust references if your entity registry uses a different ID.
4. Create a new separate dashboard, set its URL to `dashboard-house`, open the raw configuration editor and paste `dashboard.yaml`. If different URL, adjust all navigation paths. Never replace an unrelated existing dashboard. The background stays fixed and the documented image element follows the mask; the right hand panel opens the floor controls. The horizontal layout is intended for a tablet; if used on a phone, make a vertical layout and confirm the screen.
5. The weights are 1 (attic), 2 (upstairs), 4 (ground floor), 8 (basement). A floor is lit when at least one known light is on. The unconfirmed count is separate; a nonzero count means some states are not confirmed, not that any light is off. Verify all-off, one floor, multiple floors and a communication loss; do not control physical devices unintentionally.

The `fixture/virtual_lights.yaml` file is optional and intended only for reproducing the video in a separate local Home Assistant instance. It creates virtual lights with the same IDs; do not install it alongside real entities with those IDs. It is not required for your home. The house illustration is generic and is not a real photograph. The video was captured in the actual Home Assistant frontend with those virtual lights, not physical equipment.

Official documentation:
- https://www.home-assistant.io/dashboards/picture-elements/
- https://www.home-assistant.io/integrations/template/
- https://www.home-assistant.io/docs/configuration/packages/
- https://www.home-assistant.io/integrations/http/



**Choose one language.** The French and English packages share the same entity IDs; do not install both. Sixteen illustrations cover four binary floor states (2 to the power 4). For more rooms or floors, consider independent layers instead of creating one image for each combination.

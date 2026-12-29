"""Static checks only; physical Music Assistant playback is not exercised."""
from pathlib import Path
import unittest
import yaml
D = Path(__file__).parent.parent / "yaml"
class ConfigTest(unittest.TestCase):
    def load(self,name): return yaml.safe_load((D/name).read_text())
    def test_cards(self):
        x=self.load("dashboard-media-cards.yaml")
        self.assertEqual(x["type"],"vertical-stack")
        self.assertEqual(len(x["cards"]),2)
        self.assertEqual(len({c["entity"] for c in x["cards"]}),2)
        self.assertTrue(all(c["type"]=="media-control" and c["entity"].startswith("media_player.") for c in x["cards"]))
    def test_script_guard(self):
        x=self.load("office-playlist-script.yaml")
        self.assertEqual(x["variables"]["playlist_uri"],"REPLACE_WITH_PLAYLIST_URI")
        g=x["sequence"][0];self.assertIn("unavailable",g["if"][0]["value_template"])
        self.assertTrue(g["then"][0]["error"])
        a=x["sequence"][1];self.assertEqual(a["action"],"music_assistant.play_media")
        self.assertEqual(a["data"]["media_type"],"playlist")
        self.assertEqual(a["data"]["enqueue"],"replace")
        self.assertEqual(a["target"]["entity_id"],"{{ office_player }}")
    def test_button(self):
        b=self.load("playlist-button.yaml")
        self.assertEqual(b["tap_action"]["perform_action"],"script.turn_on")
        self.assertEqual(b["tap_action"]["target"]["entity_id"],b["entity"])
        self.assertIn("confirmation",b["tap_action"])
if __name__=="__main__":unittest.main(verbosity=2)

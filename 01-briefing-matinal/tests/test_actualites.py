from pathlib import Path
import json
import pytest
import yaml
from datetime import timedelta
from homeassistant.core import SupportsResponse
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import async_mock_service

KIT=Path(__file__).resolve().parents[1]
URL="https://www.lemonde.fr/rss/une.xml"
results=[]

def entry(title, link, when, **kw):
    d=dict(feed_url=URL,title=title,link=link,published_parsed=when.utctimetuple())
    d.update(kw)
    return d

@pytest.mark.parametrize("scenario",["nominal","stale","missing_date","duplicate","other_feed","future","four_entries","ai"])
async def test_actualites(hass, scenario, freezer):
    freezer.move_to("2026-12-28T06:30:00+00:00")
    dt_util.set_default_time_zone(dt_util.get_time_zone("Europe/Paris"))
    now=dt_util.utcnow()
    assert await async_setup_component(hass,"template",yaml.safe_load((KIT/"07-cache-actualites.yaml").read_text()))
    await hass.async_block_till_done()
    events=[]
    if scenario in ("nominal","ai","four_entries","duplicate"):
        events=[entry("Exemple A : transports", "https://example.test/a", now-timedelta(hours=4)),
                entry("Exemple B : économie", "https://example.test/b", now-timedelta(hours=3)),
                entry("Exemple C : culture", "https://example.test/c", now-timedelta(hours=2))]
    if scenario=="stale":events=[entry("Ancien titre","https://example.test/old",now-timedelta(hours=30))]
    if scenario=="missing_date":
        e=entry("Titre sans date","https://example.test/no",now);e.pop("published_parsed");events=[e]
    if scenario=="duplicate":events.append(entry("Exemple C : culture","https://example.test/c",now-timedelta(hours=1)))
    if scenario=="other_feed":events=[entry("Inconnu","https://example.test/unknown",now,feed_url="https://example.test/feed")]
    if scenario=="future":events=[entry("Titre futur","https://example.test/future",now+timedelta(hours=1))]
    if scenario=="four_entries":events.append(entry("Exemple D : sciences","https://example.test/d",now-timedelta(minutes=40)))
    for e in events:
        hass.bus.async_fire('feedreader',e)
        await hass.async_block_till_done()
    date=dt_util.now().date().isoformat()
    hass.states.async_set("weather.maison","rainy",{"temperature_unit":"°C"})
    hass.states.async_set("calendar.agenda","off")
    hass.states.async_set("media_player.cuisine","idle")
    hass.states.async_set("tts.exemple_francais","2026-12-27T06:00:00+00:00")
    hass.states.async_set("ai_task.exemple","2026-12-27T06:00:00+00:00")
    async_mock_service(hass,"weather","get_forecasts",response={"weather.maison":{"forecast":[{"datetime":f"{date}T12:00:00+01:00","temperature":8,"condition":"rainy"}]}},supports_response=SupportsResponse.ONLY)
    async_mock_service(hass,"calendar","get_events",response={"calendar.agenda":{"events":[]}},supports_response=SupportsResponse.ONLY)
    tts=async_mock_service(hass,"tts","speak")
    ai=async_mock_service(hass,"ai_task","generate_data",response={"data":"Bonjour, briefing de test.","conversation_id":"fictif"},supports_response=SupportsResponse.ONLY)
    cfg=yaml.safe_load((KIT/("10-script-briefing-ia-actualites.yaml" if scenario=="ai" else "09-script-briefing-actualites.yaml")).read_text())
    if scenario=="ai":cfg["sequence"][0]["variables"]["autoriser_partage_ia"]=True
    assert await async_setup_component(hass,"script",{"script":{"briefing_du_matin":cfg}})
    await hass.async_block_till_done()
    await hass.services.async_call("script","briefing_du_matin",blocking=True)
    await hass.async_block_till_done()
    assert len(tts)==1
    msg=tts[0].data['message']
    if scenario in ("nominal","ai","duplicate"):
        assert msg.count("Exemple C")==1 and msg.index("Exemple C")<msg.index("Exemple B")<msg.index("Exemple A")
    elif scenario=="four_entries":
        assert "Exemple D" in msg and "Exemple C" in msg and "Exemple B" in msg and "Exemple A" not in msg
    else:
        assert "Aucun titre récent disponible" in msg
    if scenario=="ai":
        assert len(ai)==1 and "Exemple C" not in str(ai[0].data)
    results.append({"scenario":scenario,"message":" ".join(msg.split()),"rss_entries":len(events)})
    (KIT/"resultats-actualites.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))

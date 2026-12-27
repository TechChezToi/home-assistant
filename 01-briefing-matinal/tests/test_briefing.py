from pathlib import Path
import json
import yaml
import pytest
from homeassistant.core import SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import async_mock_service

KIT=Path(__file__).resolve().parents[1]
results=[]
@pytest.mark.parametrize("scenario",["nominal","empty","weather_error","calendar_error","all_day"])
async def test_briefing(hass, scenario):
    dt_util.set_default_time_zone(dt_util.get_time_zone("Europe/Paris"))
    date=dt_util.now().date().isoformat()
    hass.states.async_set("weather.maison","rainy", {"temperature_unit":"°C"})
    hass.states.async_set("calendar.agenda","off")
    hass.states.async_set("media_player.cuisine","idle")
    hass.states.async_set("tts.exemple_francais","2026-12-27T06:00:00+00:00")
    weather={"weather.maison":{"forecast":[{"datetime":f"{date}T12:00:00+01:00","temperature":8,"condition":"rainy"}]}}
    event={"summary":"Rendez-vous de démonstration","start":f"{date}T09:30:00+01:00","end":f"{date}T10:00:00+01:00"}
    agenda={"calendar.agenda":{"events":[] if scenario=="empty" else ([{"summary":"Journée fictive","start":date,"end":date}] if scenario=="all_day" else [event])}}
    wf=async_mock_service(hass,"weather","get_forecasts",response=weather,supports_response=SupportsResponse.ONLY,raise_exception=HomeAssistantError("test indisponible") if scenario=="weather_error" else None)
    ag=async_mock_service(hass,"calendar","get_events",response=agenda,supports_response=SupportsResponse.ONLY,raise_exception=HomeAssistantError("test indisponible") if scenario=="calendar_error" else None)
    tts=async_mock_service(hass,"tts","speak")
    config=yaml.safe_load((KIT/'02-script-briefing.yaml').read_text())
    assert await async_setup_component(hass,'script',{'script':{'briefing_du_matin':config}})
    await hass.async_block_till_done()
    await hass.services.async_call('script','briefing_du_matin',blocking=True)
    await hass.async_block_till_done()
    assert len(tts)==1
    msg=tts[0].data['message']
    assert len(wf)==1 and len(ag)==1
    assert tts[0].data['media_player_entity_id']=='media_player.cuisine'
    assert 'Bonjour' in msg
    if scenario=='nominal': assert "8 degrés Celsius" in msg and '09 h 30' in msg and 'Rendez-vous de démonstration' in msg
    if scenario=='empty': assert 'Aucun rendez-vous' in msg
    if scenario=='weather_error': assert 'Prévision du jour indisponible' in msg
    if scenario=='calendar_error': assert "L'agenda est indisponible" in msg and "Aucun rendez-vous" not in msg
    if scenario=='all_day': assert 'Toute la journée' in msg
    results.append({'scenario':scenario,'message':' '.join(msg.split()),'tts_target':tts[0].data['media_player_entity_id']})
    (KIT/'resultats-tests.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))

@pytest.mark.parametrize("scenario",["ai_off","ai_ok","ai_error","ai_invalid"])
async def test_ai(hass, scenario):
    dt_util.set_default_time_zone(dt_util.get_time_zone("Europe/Paris"))
    date=dt_util.now().date().isoformat()
    hass.states.async_set("weather.maison","rainy", {"temperature_unit":"°C"})
    hass.states.async_set("calendar.agenda","off")
    hass.states.async_set("media_player.cuisine","idle")
    hass.states.async_set("tts.exemple_francais","2026-12-27T06:00:00+00:00")
    hass.states.async_set("ai_task.exemple","2026-12-27T06:00:00+00:00")
    w={"weather.maison":{"forecast":[{"datetime":f"{date}T12:00:00+01:00","temperature":8,"condition":"rainy"}]}}
    a={"calendar.agenda":{"events":[]}}
    async_mock_service(hass,"weather","get_forecasts",response=w,supports_response=SupportsResponse.ONLY)
    async_mock_service(hass,"calendar","get_events",response=a,supports_response=SupportsResponse.ONLY)
    tts=async_mock_service(hass,"tts","speak")
    generated="Bonjour, pluie et huit degrés au maximum aujourd'hui, et aucun rendez-vous. Bonne journée !"
    ai=async_mock_service(hass,"ai_task","generate_data",response={"data":"" if scenario=="ai_invalid" else generated,"conversation_id":"fictif"},supports_response=SupportsResponse.ONLY,raise_exception=HomeAssistantError("test indisponible") if scenario=="ai_error" else None)
    config=yaml.safe_load((KIT/'06-script-briefing-ia.yaml').read_text())
    config['sequence'][0]['variables']['autoriser_partage_ia']=scenario!='ai_off'
    assert await async_setup_component(hass,'script',{'script':{'briefing_du_matin_ia':config}})
    await hass.async_block_till_done()
    await hass.services.async_call('script','briefing_du_matin_ia',blocking=True)
    await hass.async_block_till_done()
    assert len(tts)==1
    msg=tts[0].data['message']
    assert len(ai)==(0 if scenario=='ai_off' else 1)
    if scenario=='ai_ok': assert msg==generated
    else: assert "8 degrés Celsius" in msg and 'Aucun rendez-vous' in msg
    results.append({'scenario':scenario,'message':' '.join(msg.split()),'ai_calls':len(ai),'tts_target':tts[0].data['media_player_entity_id']})
    (KIT/'resultats-tests.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))

async def test_automation_yaml(hass, freezer):
    from pytest_homeassistant.common import async_fire_time_changed
    freezer.move_to("2026-12-28T06:29:00+00:00")
    dt_util.set_default_time_zone(dt_util.get_time_zone("Europe/Paris"))
    calls=async_mock_service(hass,'script','briefing_du_matin')
    config=yaml.safe_load((KIT/'03-automatisation.yaml').read_text())
    config['id']='demo_briefing'
    assert await async_setup_component(hass,'automation',{'automation':[config]})
    await hass.async_block_till_done()
    entities=hass.states.async_entity_ids('automation')
    assert len(entities)==1
    assert len(calls)==0
    freezer.move_to('2026-12-28T06:30:01+00:00')
    async_fire_time_changed(hass,dt_util.utcnow())
    await hass.async_block_till_done()
    assert len(calls)==1
    await hass.services.async_call('automation','turn_off',{'entity_id':entities[0]},blocking=True)
    await hass.async_block_till_done()
    results.append({'scenario':'automation_07h30_simulee','entity':entities[0],'script_calls':len(calls)})
    (KIT/'resultats-tests.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))

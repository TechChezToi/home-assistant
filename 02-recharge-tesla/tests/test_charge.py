from pathlib import Path
import json
import pytest
import yaml
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import async_mock_service, async_fire_time_changed
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
P=Path(__file__).resolve().parents[1]
cases=[
# name UTC (Paris+1 winter), SOC, limit, rate, location, cable, switch, force, session, expected
('petite_avant_hsc','2026-12-28T00:45:00+00:00',65,75,5,'home','on','off',False,False,[]),
('petite_debut_hsc','2026-12-28T01:00:00+00:00',65,75,5,'home','on','off',False,False,['on']),
('six_heures_trop_tot','2026-12-27T23:30:00+00:00',50,80,5,'home','on','off',False,False,[]),
('six_heures_depart_01h','2026-12-28T00:00:00+00:00',50,80,5,'home','on','off',False,False,['on']),
('onze_heures_depart_23h','2026-12-27T22:00:00+00:00',25,80,5,'home','on','off',False,False,['on']),
('arret_07h','2026-12-28T06:00:00+00:00',50,80,5,'home','on','on',False,True,['off']),
('arret_heures_pleines','2026-12-28T10:00:00+00:00',50,80,5,'home','on','on',False,False,['off']),
('charge_native_precoce','2026-12-27T22:30:00+00:00',65,75,5,'home','on','on',False,False,['off']),
('session_deja_engagee','2026-12-28T00:30:00+00:00',68,75,5,'home','on','on',False,True,[]),
('cible_atteinte','2026-12-28T04:30:00+00:00',75,75,5,'home','on','on',False,True,['off']),
('cible_deja_atteinte','2026-12-28T04:30:00+00:00',75,75,5,'home','on','off',False,False,[]),
('hors_domicile','2026-12-28T01:30:00+00:00',50,80,5,'not_home','on','on',False,False,[]),
('force_hors_domicile','2026-12-28T10:00:00+00:00',50,80,5,'not_home','on','off',True,False,[]),
('cable_absent','2026-12-28T01:30:00+00:00',50,80,5,'home','off','off',True,False,[]),
('force_domicile','2026-12-28T10:00:00+00:00',50,80,5,'home','on','off',True,False,['on']),
('force_deja_en_cours','2026-12-28T10:00:00+00:00',50,80,5,'home','on','on',True,False,[]),
('force_cible_atteinte','2026-12-28T10:00:00+00:00',80,80,5,'home','on','on',True,False,['off']),
('niveau_inconnu','2026-12-28T01:30:00+00:00','unavailable',80,5,'home','on','off',False,False,[]),
('position_inconnue','2026-12-28T01:30:00+00:00',50,80,5,'unavailable','on','on',False,False,[]),
('switch_indisponible','2026-12-28T01:30:00+00:00',50,80,5,'home','on','unavailable',False,False,[]),
('vitesse_invalide','2026-12-28T01:30:00+00:00',50,80,0,'home','on','off',False,False,[]),
('niveau_inconnu_hors_hc','2026-12-28T09:00:00+00:00','unavailable',80,5,'home','on','on',False,False,['off']),
('force_annulee_hors_hc','2026-12-28T10:00:00+00:00',50,80,5,'home','on','on',False,False,['off']),
('sans_super','2026-12-27T22:00:00+00:00',65,75,5,'home','on','off',False,False,['on']),
# DST 28 March 2027: 01:00 UTC = 03:00 local, HSC missing 02 hour handled by as_timestamp
('heure_ete_fin_hc','2027-03-28T05:00:00+00:00',50,80,5,'home','on','on',False,True,['off']),
]
results=[]
@pytest.mark.parametrize('name,instant,soc,limit,rate,loc,cable,switch,force,session,expected',cases,ids=[x[0] for x in cases])
async def test_charge(hass,freezer,name,instant,soc,limit,rate,loc,cable,switch,force,session,expected):
    freezer.move_to(instant)
    dt_util.set_default_time_zone(dt_util.get_time_zone('Europe/Paris'))
    hass.states.async_set('sensor.tesla_exemple_batterie',str(soc))
    hass.states.async_set('number.tesla_exemple_limite',str(limit))
    hass.states.async_set('input_number.tesla_vitesse_points_heure',str(rate))
    hass.states.async_set('device_tracker.tesla_exemple',loc)
    hass.states.async_set('binary_sensor.tesla_exemple_cable',cable)
    hass.states.async_set('switch.tesla_exemple_charge',switch)
    hass.states.async_set('input_boolean.tesla_recharge_forcee','on' if force else 'off')
    hass.states.async_set('input_boolean.tesla_session_auto','on' if session else 'off')
    calls=[]
    async def on(call):
        if 'switch.tesla_exemple_charge' in call.data.get('entity_id',[]):
            calls.append('on')
            hass.states.async_set('switch.tesla_exemple_charge','on')
    async def off(call):
        if 'switch.tesla_exemple_charge' in call.data.get('entity_id',[]):
            calls.append('off')
            hass.states.async_set('switch.tesla_exemple_charge','off')
    async def bool_on(call):
        for eid in call.data['entity_id']:
            hass.states.async_set(eid,'on')
    async def bool_off(call):
        for eid in call.data['entity_id']:
            hass.states.async_set(eid,'off')
    hass.services.async_register('switch','turn_on',on)
    hass.services.async_register('switch','turn_off',off)
    hass.services.async_register('input_boolean','turn_on',bool_on)
    hass.services.async_register('input_boolean','turn_off',bool_off)
    cfg=yaml.safe_load((P/'01-automatisation-recharge.yaml').read_text())
    cfg['id']='demo_tesla_charge'
    if name=='sans_super':cfg['variables']['priorite_super']=False
    assert await async_setup_component(hass,'automation',{'automation':[cfg]})
    await hass.async_block_till_done()
    entity=hass.states.async_entity_ids('automation')[0]
    await hass.services.async_call('automation','trigger',{'entity_id':entity},blocking=True)
    await hass.async_block_till_done()
    assert calls==expected,(name,calls,expected)
    force_after=hass.states.get('input_boolean.tesla_recharge_forcee').state
    if name in ('force_hors_domicile','cable_absent','force_cible_atteinte'):
        assert force_after=='off'
    await hass.services.async_call('automation','turn_off',{'entity_id':entity},blocking=True)
    results.append(dict(scenario=name,heure=dt_util.now().strftime('%H:%M'),battery=soc,target=limit,action=calls,force_after=force_after,result='ok'))
    (P/'resultats-tests.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))

@pytest.mark.parametrize('scenario', ['declenchement_02h','declenchement_07h','activation_forcee','debranchement','redemarrage_force','tarif_invalide'])
async def test_declencheurs(hass,freezer,scenario):
    initial={'declenchement_02h':'2026-12-28T00:59:50+00:00','declenchement_07h':'2026-12-28T05:59:50+00:00'}.get(scenario,'2026-12-28T10:00:00+00:00')
    freezer.move_to(initial)
    dt_util.set_default_time_zone(dt_util.get_time_zone('Europe/Paris'))
    hass.states.async_set('sensor.tesla_exemple_batterie','65')
    hass.states.async_set('number.tesla_exemple_limite','75')
    hass.states.async_set('input_number.tesla_vitesse_points_heure','5')
    hass.states.async_set('device_tracker.tesla_exemple','home')
    hass.states.async_set('binary_sensor.tesla_exemple_cable','on')
    hass.states.async_set('switch.tesla_exemple_charge','on' if scenario in ('declenchement_07h','redemarrage_force') else 'off')
    hass.states.async_set('input_boolean.tesla_recharge_forcee','on' if scenario in ('debranchement','redemarrage_force') else 'off')
    hass.states.async_set('input_boolean.tesla_session_auto','on' if scenario=='declenchement_07h' else 'off')
    calls=[]
    async def on(call):
        calls.append('on')
        hass.states.async_set('switch.tesla_exemple_charge','on')
    async def off(call):
        calls.append('off')
        hass.states.async_set('switch.tesla_exemple_charge','off')
    async def ib_on(call):
        for eid in call.data['entity_id']:
            hass.states.async_set(eid,'on')
    async def ib_off(call):
        for eid in call.data['entity_id']:
            hass.states.async_set(eid,'off')
    hass.services.async_register('switch','turn_on',on)
    hass.services.async_register('switch','turn_off',off)
    hass.services.async_register('input_boolean','turn_on',ib_on)
    hass.services.async_register('input_boolean','turn_off',ib_off)
    cfg=yaml.safe_load((P/'01-automatisation-recharge.yaml').read_text())
    cfg['id']='demo_tesla_charge'
    if scenario=='tarif_invalide':
        cfg['variables']['super_fin']='08:00'
    assert await async_setup_component(hass,'automation',{'automation':[cfg]})
    await hass.async_block_till_done()
    entity=hass.states.async_entity_ids('automation')[0]
    assert not calls
    if scenario=='declenchement_02h':
        freezer.move_to('2026-12-28T01:00:01+00:00')
        async_fire_time_changed(hass,dt_util.utcnow())
        expected=['on']
    elif scenario=='declenchement_07h':
        freezer.move_to('2026-12-28T06:00:01+00:00')
        async_fire_time_changed(hass,dt_util.utcnow())
        expected=['off']
    elif scenario=='activation_forcee':
        hass.states.async_set('input_boolean.tesla_recharge_forcee','on')
        expected=['on']
    elif scenario=='debranchement':
        hass.states.async_set('binary_sensor.tesla_exemple_cable','off')
        expected=[]
    elif scenario=='redemarrage_force':
        hass.bus.async_fire(EVENT_HOMEASSISTANT_STARTED)
        expected=['off']
    else:
        await hass.services.async_call('automation','trigger',{'entity_id':entity},blocking=True)
        expected=[]
    await hass.async_block_till_done()
    assert calls==expected,(scenario,calls)
    force_after=hass.states.get('input_boolean.tesla_recharge_forcee').state
    if scenario in ('debranchement','redemarrage_force'):
        assert force_after=='off'
    await hass.services.async_call('automation','turn_off',{'entity_id':entity},blocking=True)
    results.append(dict(scenario=scenario,heure=dt_util.now().strftime('%H:%M'),battery=65,target=75,action=calls,force_after=force_after,result='ok',test='déclencheur réel ou tarif invalide'))
    (P/'resultats-tests.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))

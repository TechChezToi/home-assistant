# U.S. localization — HomeTech Unpacked

The United States has no universal off-peak schedule. A time-of-use (TOU) utility rate or separate managed charging reward is required to realize price/time benefits. Some customers have a flat price. Verify your bill, total delivered rate, enrollment, summer/weekday differences, meter/charger requirements, and actual local time zone.

## Examples verified 28 December 2026
- Georgia Power Overnight Advantage: super off-peak 11 p.m.–7 a.m. every day. On-peak weekday summer 2–7 p.m.; other hours off-peak. https://www.georgiapower.com/residential/rate-plans/overnight-advantage.html
- PG&E EV2-A: cheapest 12 a.m.–3 p.m. daily; peak 4–9 p.m.; partial peak 3–4 p.m. and 9 p.m.–midnight. https://ev.pge.com/rates?open-historical=1
- SDG&E: certain plans have super off-peak midnight–6 a.m. and 10 a.m.–2 p.m. weekdays; midnight–2 p.m. weekends/holidays. https://www.sdge.com/total-electric-rates and https://marketplace.sdge.com/super-off-peak-residential
- Con Edison: dedicated residential TOU off-peak midnight–8 a.m. https://www.coned.com/en/our-energy-future/electric-vehicles/electric-vehicles-and-your-bill. SmartCharge NY is a distinct incentive for eligible customers, not cumulative with specified residential TOU options. https://www.coned.com/en/save-money/rebates-incentives-tax-credits/rebates-incentives-tax-credits-for-residential-customers/electric-vehicle-rewards/electric-vehicle-charging-rewards-faq

## Georgia example for the existing overnight automation
Use `hc_debut: "23:00"`, `hc_fin: "07:00"`, `priorite_super: false`. The entire charging window is already the cheapest tier; there is no distinct 2–6 a.m. sub-window in this plan. Keep 23:00 and 07:00 time triggers; the 02:00 trigger is redundant. Use the actual Tesla charge limit and measured percentage points/hour. The alternate YAML is a demo-only candidate derived from the tutorial automation. Import it only in a simulated environment first; the YAML itself does not make the automation disabled in the editor. All fictional entity IDs remain unchanged, and the original source and tests remain intact. Disable auto-charging control if actual equipment, timing, locality or availability cannot be verified. No modification of charging current or charge limit.

The tutorial's three-price 23:00–07:00 + 02:00–06:00 sub-window is explicitly illustrative. Do not copy it unchanged. The overnight script does **not** implement multi-window daytime charging, dynamic rates, utility reward enrollment, weekends/seasons or price forecasts. PG&E/SDG&E profiles require a generalized scheduler or native schedule. A customer with flat pricing will not save purely by shifting timing; they may still benefit from charging readiness or managing demand. No guaranteed savings.

Validation: original HA engine test `sans_super` verified no extra-cheap priority (European timezone in that test). `test_georgia.py` below is independently tested pure schedule math and YAML shape, not native HA engine or an actual vehicle. No live HA changes. The example's 8-hour window may be 7 or 9 elapsed hours across daylight-saving transitions; confirm utility billing treatment.

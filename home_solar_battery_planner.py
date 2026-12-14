#!/usr/bin/env python3
"""Home Solar Battery Planner."""
import math
from dataclasses import dataclass

@dataclass
class Home:
    name:str; daily_units:float  # kWh/day
    backup_hours:float=6; sun_hours:float=5.0  # peak sun hours, Rajasthan ~5.5
    tariff:float=8.0  # Rs per unit
    roof_sqft:float=600

def plan(h):
    # panel sizing: generation = kW * sun_hours * 0.8 system efficiency
    kw_needed=h.daily_units/(h.sun_hours*0.8)
    kw=math.ceil(kw_needed*2)/2  # round up to 0.5 kW steps
    panels=math.ceil(kw*1000/550)  # 550W panels
    roof_needed=panels*28  # sq ft per panel incl spacing
    daily_gen=kw*h.sun_hours*0.8
    monthly_gen=daily_gen*30
    monthly_bill_before=h.daily_units*30*h.tariff
    self_use=min(monthly_gen,h.daily_units*30)
    export=max(0,monthly_gen-h.daily_units*30)
    monthly_saving=self_use*h.tariff+export*h.tariff*0.5  # net metering export at half
    # battery: backup load assumed 40% of daily load spread over backup hours
    backup_load_kw=(h.daily_units*0.4)/h.backup_hours if h.backup_hours else 0
    battery_kwh=backup_load_kw*h.backup_hours/0.8  # 80% depth of discharge (Li-ion)
    battery_kwh=math.ceil(battery_kwh*2)/2
    # costs (India 2026 approx, after PM Surya Ghar subsidy up to Rs78,000 for 3kW+)
    solar_cost=kw*60000
    subsidy=min(78000, 30000*min(kw,2)+18000*max(0,min(kw,3)-2)) if kw>=1 else 0
    battery_cost=battery_kwh*22000
    net_cost=solar_cost-subsidy+battery_cost
    payback=net_cost/(monthly_saving*12) if monthly_saving else float("inf")
    co2_saved=monthly_gen*12*0.82/1000  # tonnes/year, grid factor 0.82 kg/kWh
    return locals()

def report(h):
    p=plan(h)
    print(f"=== {h.name}: {h.daily_units} units/day, tariff Rs{h.tariff}/unit ===")
    print(f"Recommended: {p['kw']} kW rooftop ({p['panels']} x 550W panels, ~{p['roof_needed']} sq ft roof"
          + (" - ROOF TOO SMALL!" if p['roof_needed']>h.roof_sqft else " - fits") + ")")
    print(f"Generation ~{p['daily_gen']:.1f} units/day, {p['monthly_gen']:.0f}/month")
    print(f"Battery for {h.backup_hours}h backup: {p['battery_kwh']} kWh Li-ion")
    print(f"Cost: solar Rs{p['solar_cost']:,.0f} - subsidy Rs{p['subsidy']:,.0f} + battery Rs{p['battery_cost']:,.0f} = Rs{p['net_cost']:,.0f}")
    print(f"Bill before Rs{p['monthly_bill_before']:,.0f}/month, saving ~Rs{p['monthly_saving']:,.0f}/month")
    print(f"Payback ~{p['payback']:.1f} years | CO2 saved ~{p['co2_saved']:.1f} tonnes/year\n")

def demo():
    report(Home("Sagwara home (AC + fridge + lights)",12,backup_hours=6,sun_hours=5.5))
    report(Home("Small home",6,backup_hours=4,sun_hours=5.0,roof_sqft=300))
    report(Home("Large home + EV",25,backup_hours=8,sun_hours=5.5,roof_sqft=1200))

if __name__=="__main__": demo()

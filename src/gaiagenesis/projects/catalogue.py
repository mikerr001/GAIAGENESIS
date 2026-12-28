"""Versioned starter component definitions."""
from copy import deepcopy

CATALOGUE = {
 "enclosure": ("generic-enclosure","enclosure",[("water_in","Water inlet","in","material","water"),("water_out","Water outlet","out","material","water"),("gas_in","Gas inlet","in","material","gas_mixture"),("gas_out","Gas outlet","out","material","gas_mixture")],{"shape":"rectangular","length_m":2.0,"width_m":1.0,"height_m":1.0}),
 "crop_unit": ("generic-crop-unit","crop_unit",[("water_in","Irrigation inlet","in","material","water"),("drain_out","Drain outlet","out","material","water"),("gas_in","Gas inlet","in","material","gas_mixture"),("gas_out","Gas outlet","out","material","gas_mixture")],{"shape":"rectangular","length_m":1.0,"width_m":0.5,"height_m":0.5}),
 "algal_unit": ("generic-algal-unit","algal_unit",[("medium_in","Culture medium inlet","in","material","culture_medium"),("medium_out","Culture medium outlet","out","material","culture_medium"),("gas_in","Gas inlet","in","material","gas_mixture"),("gas_out","Gas outlet","out","material","gas_mixture"),("power_in","Electrical input","in","energy","electricity")],{"shape":"rectangular","length_m":1.0,"width_m":0.25,"height_m":0.5}),
 "reservoir": ("generic-reservoir","reservoir",[("inlet","Reservoir inlet","in","material","water"),("outlet","Reservoir outlet","out","material","water")],{"shape":"cylindrical","diameter_m":0.8,"height_m":1.0}),
 "pump": ("generic-pump","pump",[("inlet","Pump inlet","in","material","water"),("outlet","Pump outlet","out","material","water"),("power_in","Electrical input","in","energy","electricity"),("control_in","Control input","in","signal","control")],{"shape":"box","length_m":0.3,"width_m":0.2,"height_m":0.2}),
 "gas_exchange": ("generic-gas-exchange","gas_exchange",[("gas_in","Gas inlet","in","material","gas_mixture"),("gas_out","Gas outlet","out","material","gas_mixture"),("power_in","Electrical input","in","energy","electricity"),("control_in","Control input","in","signal","control")],{"shape":"box","length_m":0.5,"width_m":0.3,"height_m":0.3}),
 "energy": ("generic-energy-source","energy",[("power_out","Electrical output","out","energy","electricity")],{"shape":"box","length_m":0.4,"width_m":0.3,"height_m":0.2}),
 "sensor": ("generic-sensor","sensor",[("signal_out","Measurement output","out","signal","measurement")],{"shape":"box","length_m":0.1,"width_m":0.1,"height_m":0.05}),
 "controller": ("generic-controller","controller",[("signal_in","Measurement input","in","signal","measurement"),("control_out","Control output","out","signal","control")],{"shape":"box","length_m":0.2,"width_m":0.15,"height_m":0.08}),
}

def component_definition(category: str) -> dict:
 if category not in CATALOGUE: raise ValueError(f"Unknown component category: {category}")
 definition_id, category_name, ports, geometry = CATALOGUE[category]
 return {"definition_id":definition_id,"version":"1.0.0","category":category_name,"ports":[{"port_id":p[0],"name":p[1],"direction":p[2],"domain":p[3],"medium":p[4]} for p in ports],"geometry":deepcopy(geometry)}

def component_categories() -> list[dict]:
 return [{"category":k,"definition_id":v[0],"version":"1.0.0"} for k,v in CATALOGUE.items()]

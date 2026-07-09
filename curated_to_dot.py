# -*- coding: utf-8 -*-
"""
Created on Sun Feb 19 13:52:07 2023

@author: kent_
"""
import networkx as nx
import matplotlib.pyplot as plt
from collections import namedtuple
import docs
import pydot

Node = namedtuple("Node", "label type")

pref = [('Desc_SpaceElevatorPart_2_C', 'Recipe_Alternate_FlexibleFramework_C'),
 ('Desc_ModularFrame_C', 'Recipe_Alternate_ModularFrame_C'),
 ('Desc_IronPlateReinforced_C', 'Recipe_Alternate_ReinforcedIronPlate_2_C'),
 ('Desc_IronPlate_C', 'Recipe_Alternate_SteelCoatedPlate_C'),
 ('Desc_SteelIngot_C', 'Recipe_Alternate_CokeSteelIngot_C'),
 ('Desc_HeavyOilResidue_C', 'Recipe_Rubber_C'),
 ('Desc_LiquidOil_C', 'Recipe_CrudeOil_C'),
 ('Desc_Plastic_C', 'Recipe_Plastic_C'),
 ('Desc_Wire_C', 'Recipe_Alternate_FusedWire_C'),
 ('Desc_CopperIngot_C', 'Recipe_Alternate_CopperAlloyIngot_C'),
 ('Desc_GoldIngot_C', 'Recipe_IngotCaterium_C'),
 ('Desc_Rubber_C', 'Recipe_Rubber_C'),
 ('Desc_ElectromagneticControlRod_C',
  'Recipe_Alternate_ElectromagneticControlRod_1_C'),
 ('Desc_Stator_C', 'Recipe_Alternate_Stator_C'),
 ('Desc_HighSpeedWire_C', 'Recipe_Alternate_Quickwire_C'),
 ('Desc_HighSpeedConnector_C', 'Recipe_Alternate_HighSpeedConnector_C'),
 ('Desc_Silica_C', 'Recipe_Silica_C'),
 ('Desc_CircuitBoard_C', 'Recipe_Alternate_CircuitBoard_1_C'),
 ('Desc_CopperSheet_C', 'Recipe_Alternate_SteamedCopperSheet_C'),
 ('Desc_Water_C', 'Recipe_AluminumScrap_C'),
 ('Desc_AluminaSolution_C', 'Recipe_AluminaSolution_C'),
 ('Desc_Coal_C', 'Recipe_Coal_C'),
 ('Desc_SulfuricAcid_C', 'Recipe_SulfuricAcid_C'),
 ('Desc_AluminumCasing_C', 'Recipe_AluminumCasing_C'),
 ('Desc_AluminumIngot_C', 'Recipe_PureAluminumIngot_C'),
 ('Desc_AluminumScrap_C', 'Recipe_AluminumScrap_C'),
 ('Desc_SpaceElevatorPart_3_C', 'Recipe_Alternate_HighSpeedWiring_C'),
 ('Desc_ModularFrameHeavy_C', 'Recipe_Alternate_ModularFrameHeavy_C'),
 ('Desc_SteelPlateReinforced_C', 'Recipe_Alternate_EncasedIndustrialBeam_C'),
 ('Desc_Cement_C', 'Recipe_Alternate_WetConcrete_C'),
 ('Desc_Computer_C', 'Recipe_Alternate_Computer_1_C'),
 ('Desc_ComputerSuper_C', 'Recipe_Alternate_SuperStateComputer_C'),
 ('Desc_Motor_C', 'Recipe_Alternate_Motor_1_C'),
 ('Desc_Rotor_C', 'Recipe_Alternate_Rotor_C'),
 ('Desc_CrystalOscillator_C', 'Recipe_Alternate_CrystalOscillator_C'),
 ('Desc_QuartzCrystal_C', 'Recipe_Alternate_PureQuartzCrystal_C'),
 ('Desc_SpaceElevatorPart_1_C', 'Recipe_Alternate_PlasticSmartPlating_C'),
 ('Desc_MotorLightweight_C', 'Recipe_Alternate_TurboPressureMotor_C'),
 ('Desc_ModularFrameFused_C', 'Recipe_Alternate_HeatFusedFrame_C'),
 ('Desc_NitricAcid_C', 'Recipe_NitricAcid_C'),
 ('Desc_GasTank_C', 'Recipe_GasTank_C'),
 ('Desc_LiquidFuel_C', 'Recipe_LiquidFuel_C'),
 ('Desc_ModularFrameLightweight_C', 'Recipe_Alternate_RadioControlSystem_C'),
 ('Desc_CoolingSystem_C', 'Recipe_CoolingSystem_C'),
 ('Desc_AluminumPlateReinforced_C', 'Recipe_Alternate_HeatSink_1_C'),
 ('Desc_Fuel_C', 'Recipe_Fuel_C'),
 ('Desc_FluidCanister_C', 'Recipe_FluidCanister_C'),
 ('Desc_PolymerResin_C', 'Recipe_LiquidFuel_C'),
 ('Desc_PlutoniumFuelRod_C', 'Recipe_PlutoniumFuelRod_C'),
 ('Desc_PlutoniumCell_C', 'Recipe_PlutoniumCell_C'),
 ('Desc_NonFissibleUranium_C', 'Recipe_NonFissileUranium_C')]

recipes_to_avoid = [
    "Recipe_PackagedWater_C",
    "Recipe_Concrete_C",
    "Recipe_IngotCopper_C",
    "Recipe_Screw_C",
    "Recipe_CircuitBoard_C",
    "Recipe_UnpackageWater_C",
    "Recipe_Alternate_PureIronIngot_C",
    "Recipe_Alternate_ClassicBattery_C",
    "Recipe_Alternate_Beacon_1_C",
    "Recipe_Fabric_C",
    "Recipe_Alternate_ElectrodeCircuitBoard_C",
    ]

items, recipes = docs.read()

preferred = {}
for (k,v) in pref:
    preferred[k] = recipes[v]

def find_recipe_for(item):
    if item.id in preferred:
        return preferred[item.id]
    
    recipe_options = []
    for recipe in recipes.values():
        if recipe.id in recipes_to_avoid:
            continue
        if item in recipe.products:
            recipe_options.append(recipe)
            
    if len(recipe_options) == 0:
        return None
    
    if len(recipe_options) > 1:
        print("Which recipe for " + item.name + "?")
        for i in range(len(recipe_options)):
            print("[" + str(i) + "] " + recipe_options[i].name)
        chosen = int(input())
        preferred[item.id] = recipe_options[chosen]
        return recipe_options[chosen]
    else:
        return recipe_options[0]

def add_recipe_tree_for_item(G, item, parentId):
    recipe = find_recipe_for(item)
    if recipe is None:
        print("No recipe found for " + item.name)
    if recipe is not None and not G.has_edge(recipe.id, parentId):
        G.add_node(recipe.id, label=recipe.name)
        if parentId is not None:
            G.add_edge(recipe.id, parentId)
        for ingredient in recipe.ingredients:
            add_recipe_tree_for_item(G, ingredient, recipe.id)

def build_graph(outputs):

    G = nx.DiGraph()
    
    for output in outputs:
        item = items[output]
        
        add_recipe_tree_for_item(G, item, None)

            
    return G

outputs = [ "Desc_SpaceElevatorPart_6_C", 
           "Desc_SpaceElevatorPart_7_C",
           "Desc_SpaceElevatorPart_8_C",
           "Desc_SpaceElevatorPart_9_C",
           "Desc_Fuel_C",
           'Desc_HazmatFilter_C',
           "Desc_PlutoniumFuelRod_C",
           ]
    
G = build_graph(outputs)
# nx.write_dot(G, "test1.dot")

nx.drawing.nx_pydot.write_dot(G, "curated_graph.dot")


# plt.show()

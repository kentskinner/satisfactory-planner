# -*- coding: utf-8 -*-
"""
Created on Sat Feb 18 12:44:19 2023

@author: kent_
"""
from map_visualization import plot_result
import factory_location
from factory_location import FactoryDefinition

resources = factory_location.read_resources()

megafactory = FactoryDefinition("Megafactory",
                  [
                      ('Copper Ore', 4200),
                      ('Iron Ore', 3825),
                      ('Coal', 1816),
                      ('Caterium Ore', 547),
                      ('Bauxite', 346),
                      #('Nitrogen Gas', 225),
                      ('Limestone', 750),
                      ('Raw Quartz', 223),
                      ('Sulfur', 50),
                      ('Crude Oil', 2159),
                  ], [])

supercomputer_4 = FactoryDefinition("Supercomputer (4 per minute)",
                  [
                      ('Copper Ore', 538),
                      ('Iron Ore', 26),
                      ('Coal', 26),
                      ('Caterium Ore', 499),
                      ('Raw Quartz', 121),
                      ('Crude Oil', 391),
                  ], [])

oc_supercomputer_20 = FactoryDefinition("OC Supercomputer (20 per minute)",
                  [
                      ('Copper Ore', 783),
                      ('Iron Ore', 495),
                      ('Caterium Ore', 122),
                      ('Raw Quartz', 297),
                      ('Crude Oil', 7305),
                      ('Bauxite', 2200),
                      ('Limestone', 66),
                  ], [])

super_state_computer_20 = FactoryDefinition("Super-state computer (20 per minute)",
                  [
                      ('Copper Ore', 456),
                      ('Iron Ore', 487),
                      ('Caterium Ore', 300),
                      ('Crude Oil', 369),
                      ('Bauxite', 420),
                      ('Sulfur', 300),
                  ], [])

heavy_modular_10 = FactoryDefinition("Heavy Modular (10 per minute)",
                  [
                      ('Iron Ore', 2475),
                      ('Coal', 1025),
                      #('Nitrogen Gas', 225),
                      ('Limestone', 750),
                  ], [])

battery_20 = FactoryDefinition("Battery (20 per minute)",
                  [
                      ('Bauxite', 70),
                      ('Sulfur', 50),
                      ('Raw Quartz', 5),
                      ('Coal', 15),
                  ], [])

# For all final products
refineries =  FactoryDefinition("Refineries",
                  [
                      ('Crude Oil', 2278),
                  ], [])

alum = FactoryDefinition("Aluminium Stuff",
                  [
                      ('Bauxite', 2050)
                 ], [])

factories_required = [
    refineries,
    alum,
    # oc_supercomputer_20,
    # super_state_computer_20,
    #supercomputer_4,
    # heavy_modular_10,
    #battery_20
    
    # FactoryDefinition("Assembly Director System (4 per minute)",
    #                   [
    #                       ('Copper Ore', 8069),
    #                       ('Iron Ore', 7725),
    #                       ('Coal', 6500),
    #                       ('Caterium Ore', 5000),
    #                       ('Limestone', 3000),
    #                       ('Raw Quartz', 1500),
    #                       ('Crude Oil', 3010),
    #                   ], []),
    
    # FactoryDefinition("Steelworks", 
    #                   [('Iron Ore', 80), ('Coal', 80)], 
    #                   [('Steel Ingot', 80)]),
    # FactoryDefinition("Copper Sheets", [('Copper Ore', 1212)], []),
    # FactoryDefinition("Wire", [('Copper Ore', 133)], []),
    # FactoryDefinition("Caterium smelter", [('Caterium Ore', 1248)], []),
    # FactoryDefinition("Oil Refinery", [('Crude Oil', 967)], []),
    # FactoryDefinition("Silicaworks", [('Raw Quartz', 303)], []),
    #FactoryDefinition("Alternate: Silicon Circuit Board", [('Copper Sheet', 506),('Silica',506)], []),
]

results = factory_location.place_factories(factories_required)
for name in results:
    plot_result(resources, name, results[name])
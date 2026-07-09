# -*- coding: utf-8 -*-
"""
Created on Sun Feb 19 13:52:07 2023

@author: kent_
"""
import networkx as nx
import matplotlib.pyplot as plt
import factory_location

import random

resources = factory_location.read_resources()

node_1_candidate_positions = [ (r.position.x, r.position.y) for r in resources if r.type=="Copper Ore" and 
                              r.purity == factory_location.Purity.PURE]
node_2_candidate_positions = [ (r.position.x, r.position.y) for r in resources if r.type=="Coal" and 
                              r.purity == factory_location.Purity.PURE]
node_3_candidate_positions = [ (r.position.x, r.position.y) for r in resources if r.type=="Iron Ore" and
                              r.purity == factory_location.Purity.PURE]


G = nx.DiGraph()

G.add_edges_from([
    ['Copper Ore 1', 'Copper Smelter 1'],
    ['Copper Smelter 1', 'Wire 1'],
    ['Wire 1', 'Stator 1'],
    ['Coal 1', 'Steel Ingot 1'],
    ['Steel Ingot 1', 'Steel Pipe 1'],
    ['Steel Pipe 1', 'Stator 1'],
    ['Iron Ore 1', 'Steel Ingot 1'],
    ['Iron Ore 1', 'Iron Ingot 1'],
    ['Iron Ingot 1', 'Iron Rod 1'],
    ['Iron Ingot 1', 'Iron Rod 2'],
    ['Iron Rod 1', 'Screw 1'],
    ['Screw 1', 'Rotor 1'],
    ['Iron Rod 2', 'Rotor 1'],
    ['Rotor 1', 'Motor 1'],
    ['Stator 1', 'Motor 1']
])

initial_positions = {
    'Copper Ore 1': node_1_candidate_positions[0],
    'Coal 1': node_2_candidate_positions[0],
    'Iron Ore 1': node_3_candidate_positions[0]
   }


pos = nx.spring_layout(G, pos=initial_positions, fixed=initial_positions.keys())

nx.draw_networkx(G, pos=pos, arrows=True)
plt.show()

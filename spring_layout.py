# -*- coding: utf-8 -*-
"""
Created on Sun Feb 19 12:59:39 2023

@author: kent_
"""

from collections import namedtuple
from enum import Enum

from factory_location import Point
import factory_location
import networkx as nx

import numpy as np
import matplotlib.pyplot as plt


Solution = namedtuple("Solution", "factories")

Factory = namedtuple("Factory", "location input_factories")

def all_locations(factory):
    locations = [ factory.location ]
    for input in factory.input_factories:
        locations += all_locations(input)
    return locations

def plot_factory(factory):
    locations = all_locations(factory)
    
    X1 = [ r.x for r in locations ]
    Y1 = [ -r.y for r in locations ]
    
    plt.scatter(X1,Y1,color='black',s=10)
    # plt.scatter(X2,Y2,c=colors,s=10)
    # plt.scatter([ location.x ], [ -location.y ], color='red', s=10)
    
#    plt.title(name)
    
    plt.show()
    
    # layout = nx.spring_layout(graph, weight='capacity', dim=2, k=20, pos={'A': [-3, -3], 'H': [5, 1]})
    
    
    G = nx.Graph()
    G.add_edges_from([[1,2], [2,3], [3,4], [5,4], [6,4]])
    pos = nx.spring_layout(G, pos={1: [-3, -3], 5: [ -1, 3], 6: [5,1] }, fixed=[1, 5, 6])

    nx.draw_networkx(G, pos)
    plt.show()



def cost(factory):
    total_conveyors = 0
    for input in factory.input_factories:
        total_conveyors += factory_location.dist2(factory.location, input.location)
        total_conveyors += cost(input)
    return total_conveyors

copper_miner_1 = Factory(location=Point(167904, -116373), input_factories=[])
copper_smelter_1 = Factory(location=Point(178000, -110000), input_factories=[copper_miner_1])
copper_sheets_1 = Factory(location=Point(179000, -110000), input_factories=[copper_smelter_1])

raw_quartz_miner1 = Factory(location=Point(178000, -130000), input_factories=[])
silica_1 = Factory(location=Point(178000, -110000), input_factories=[raw_quartz_miner1])

silicon_circuit_board = Factory(location=Point(18000, -110000), input_factories=[copper_sheets_1, silica_1])

print(cost(silicon_circuit_board))

plot_factory(silicon_circuit_board)
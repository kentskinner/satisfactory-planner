# -*- coding: utf-8 -*-
"""
Created on Sat Feb 18 10:48:19 2023

@author: kent_
"""

import numpy as np
import matplotlib.pyplot as plt
from factory_location import FactoryPlacementResult

def plot_result(resources, name, factory_placement_result):
    location = factory_placement_result.position
    
    X1 = [ r.position.x for r in resources ]
    Y1 = [ -r.position.y for r in resources ]
    
    X2 = [ r[0].position.x for r in factory_placement_result.input_resources ]
    Y2 = [ -r[0].position.y for r in factory_placement_result.input_resources ]
    
    colors = []
    for r in factory_placement_result.input_resources:
        if r[0].type == "Coal":
            colors.append("black")
        else:
            colors.append("grey")
    
    plt.scatter(X1,Y1,color='#eeeeee',s=10)
    plt.scatter(X2,Y2,c=colors,s=10)
    plt.scatter([ location.x ], [ -location.y ], color='red', s=10)
    
    plt.title(name)
    
    plt.show()

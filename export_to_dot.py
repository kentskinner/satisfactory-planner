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

items, recipes = docs.read()

def build_graph():

    G = nx.DiGraph()
    
    for item in items.values():
        size = 1.0
        if item.type == "Resource":
            size = 10.0
        G.add_node(item.id, label=item.name, type=item.type, size=size)
    
    for recipe in list(recipes.values()):
        
        recipe_id = recipe.id
        G.add_node(recipe_id, label=recipe.name + " Factory", type="Recipe", size=2.0)
        
        for p in recipe.products:
            # G.add_node(p.id, label=p.name, type="Item")
            # G.add_edge(recipe_id, p.id, weight=100.0)
            G.add_edge(recipe_id, p.id)
        for i in recipe.ingredients:
            weight = 1.0
            if i.type == "Resource":
                weight = 50.0
            # G.add_node(i.id, label=i.name,type="Item")
            # G.add_edge(i.id, recipe_id, weight=weight)
            G.add_edge(i.id, recipe_id)
            
    return G

def build_graph_with_unique_resource_nodes():

    G = nx.DiGraph()
    
    for item in items.values():
        G.add_node(item.id, label=item.name, type=item.type)
    
    next_id = 1
    for recipe in list(recipes.values()):
        
        recipe_id = recipe.id
        G.add_node(recipe_id, label=recipe.name + " Factory", type="Recipe")
        
        for p in recipe.products:
            #  G.add_node(p.id, label=p.name, type="Item")
            # G.add_edge(recipe_id, p.id, weight=100.0)
            G.add_edge(recipe_id, p.id)
        for i in recipe.ingredients:
            G.add_node(next_id, label=i.name, type="Item")
            G.add_edge(i.id, recipe_id)
            next_id += 1
            
    return G
    
G = build_graph()
# nx.write_dot(G, "test1.dot")

nx.drawing.nx_pydot.write_dot(G, "test.dot")


# plt.show()

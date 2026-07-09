import json
import math
from collections import namedtuple
from enum import Enum

class Purity(Enum):
    IMPURE = 1
    NORMAL = 2
    PURE = 3

Point = namedtuple("Point", "x y")
Resource = namedtuple("Resource", "id type position purity")
FactoryPlacementResult = namedtuple("FactoryPlacementResult", "position input_resources resource_usages")
FactoryDefinition = namedtuple("FactoryDefinition", "name inputs outputs")

def resource_yield(marker):
    multiplier = 10
    if (marker.type == 'Crude Oil'):
        multiplier = 5
    if marker.purity == Purity.IMPURE:
        return 30*multiplier
    if marker.purity == Purity.NORMAL:
        return 60*multiplier

    return min(780, 120*multiplier)


def read_resources():
    f = open("MapData.json")
    data = json.load(f)
    options = data["options"]
    resource_nodes = options[0]["options"]
    resources = []
    for node_type in resource_nodes:
        # print(node_type["name"])
        # materials[node_type["name"]] = node_type["options"]
        for opt in node_type["options"]:
            # print("   " + opt["name"])
            for marker in opt["markers"]:
                purity = Purity.NORMAL
                if (marker["purity"] == "impure"):
                    purity = Purity.IMPURE
                if (marker["purity"] == "pure"):
                    purity = Purity.PURE
                resources.append(Resource(marker["pathName"], node_type["name"], Point(
                    marker["x"], marker["y"]), purity))

    return resources


def find_world_size():
    min_x, max_x = 0, 0
    min_y, max_y = 0, 0
    for resource in resources:
        min_x = min(min_x, resource.position.x)
        max_x = max(max_x, resource.position.x)
        min_y = min(min_y, resource.position.y)
        max_y = max(max_y, resource.position.y)
    return (Point(min_x, min_y), Point(max_x, max_y))


def dist2(p1, p2):
    dx = p1[0] - p2[0]
    dy = p1[1] - p2[1]
    return math.sqrt(dx*dx + dy*dy)


resources = read_resources()

world_size = find_world_size()
min_x, max_x = world_size[0][0], world_size[1][0]
min_y, max_y = world_size[0][1], world_size[1][1]

materials = {}

band_width = 100000.0
band_resolution = 10000.0


# iron = materials["Iron Ore"]

max_count = 0
max_band_x = 0


def place_factory(position, inputs, resource_usages):
    # Greedily consume inputs by distance

    resources_used = []
    total_conveyor_length = 0
    
    new_resource_usages={}
    for k in resource_usages:
        new_resource_usages[k] = resource_usages[k]

    for input_name, input_rate in inputs:

        candidate_inputs = sorted(
            [r for r in resources if r.type == input_name], key=lambda r: dist2(position, r.position))

        required = input_rate
        for resource in candidate_inputs:
            available = resource_yield(resource)
            if resource.id in resource_usages:
                available -= resource_usages[resource.id];
            amount = min(required, available)
            required -= amount
            total_conveyor_length += dist2(position, resource.position)
            resources_used.append((resource, amount))
            
            if (resource.id in new_resource_usages):
                new_resource_usages[resource.id] += amount
            else:
                new_resource_usages[resource.id] = amount
            
            if required <= 0:
                break
        if required > 0:
            raise "Ran out of resources"
            
    cost = (total_conveyor_length + dist2(position, [300000,-100000])) / 100.0
    # cost = total_conveyor_length / 100.0

    return resources_used, len(resources_used), cost, new_resource_usages


def find_optimal_factory_position(inputs, resolution_in_meters, resources_used):
    x = min_x
    y = min_y
    best = max_x - min_x
    best_result = ""
    while x < max_x:
        y = min_y
        while y < max_y:
            result = place_factory(Point(x, y), inputs, resources_used)
            cost = result[2]
            if cost < best:
                best = cost
                best_result = FactoryPlacementResult(position=Point(x, y), input_resources=result[0], resource_usages=result[3])

            y += resolution_in_meters * 100.0
        x += resolution_in_meters * 100.0
    return best_result

def place_factories(factories_required):
    results = {}
    used = {}
    for factory_definition in factories_required:
        inputs = factory_definition.inputs
        result = find_optimal_factory_position(inputs, 100, used)
        used = result[2]
        results[factory_definition.name] = result
    return results

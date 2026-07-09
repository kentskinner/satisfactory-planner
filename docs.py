import json
import math
from collections import namedtuple
from enum import Enum
import ijson
import re

Item = namedtuple("Item", "id name type form")
Recipe = namedtuple("Recipe",
                    "id name ingredients products "
                    "ingredient_amounts product_amounts duration power")

def process_items(items, items_by_classname, item_type):
    for item in items:
        classname = item["ClassName"]
        # print("   " + classname)
        name = item.get("mDisplayName") or classname
        form = item.get("mForm", "RF_SOLID")
        items_by_classname[classname] = Item(id=classname, name=name,
                                             type=item_type, form=form)
        
def is_made_by_machine(recipe_data):
    if ("Manufacturer" in recipe_data["mProducedIn"]):
        return True
    if ("Constructor" in recipe_data["mProducedIn"]):
        return True
    if ("Assembler" in recipe_data["mProducedIn"]):
        return True
    if ("Blender" in recipe_data["mProducedIn"]):
        return True
    if ("Refinery" in recipe_data["mProducedIn"]):
        return True
    if ("Smelter" in recipe_data["mProducedIn"]):
        return True
    if ("Foundry" in recipe_data["mProducedIn"]):
        return True
    
    return True

ingredient_pattern = re.compile("\.(Desc_[a-zA-Z0-9_]+)")
ingredient_amount_pattern = re.compile("\.(Desc_[a-zA-Z0-9_]+)[^,)]*,Amount=(\d+)")
building_pattern = re.compile("\.(Build_[a-zA-Z0-9_]+)")

def recipe_power(recipe, buildings_power, variable_buildings):
    """Average MW drawn by the machine this recipe runs in. Variable power
    machines (accelerator, converter, quantum encoder) specify a per-recipe
    range; the average is constant + factor/2."""
    for build_classname in building_pattern.findall(recipe["mProducedIn"]):
        if build_classname not in buildings_power:
            continue
        power = buildings_power[build_classname]
        if build_classname in variable_buildings:
            power += (float(recipe["mVariablePowerConsumptionConstant"])
                      + float(recipe["mVariablePowerConsumptionFactor"]) / 2.0)
        return power
    return 0.0

def parse_items(items_string, items_by_classname):
    items_classnames = ingredient_pattern.findall(items_string)
    return [ items_by_classname[classname] for classname in items_classnames ]

def parse_items_with_amounts(items_string, items_by_classname):
    # Fluid and gas amounts are stored x1000 (they are in liters,
    # rates elsewhere are in cubic meters).
    result = []
    for (classname, amount) in ingredient_amount_pattern.findall(items_string):
        item = items_by_classname[classname]
        amount = float(amount)
        if item.form in ("RF_LIQUID", "RF_GAS"):
            amount /= 1000.0
        result.append((item, amount))
    return result


def process_recipes(recipes, items_by_classname, recipes_by_classname,
                    buildings_power, variable_buildings):
    for recipe in recipes:
        if not is_made_by_machine(recipe):
            continue
        if "Christmas" in recipe["mRelevantEvents"]:
            continue
        classname = recipe["ClassName"]
        name = recipe["mDisplayName"].replace(":", " ")

        try:
            ingredients = parse_items_with_amounts(recipe["mIngredients"], items_by_classname)
            products = parse_items_with_amounts(recipe["mProduct"], items_by_classname)
            duration = float(recipe["mManufactoringDuration"])
            power = recipe_power(recipe, buildings_power, variable_buildings)

            recipes_by_classname[classname] = Recipe(id=classname, name=name,
                                          ingredients=[i for (i, a) in ingredients],
                                          products=[p for (p, a) in products],
                                          ingredient_amounts=[a for (i, a) in ingredients],
                                          product_amounts=[a for (p, a) in products],
                                          duration=duration,
                                          power=power)
        except Exception as ex:
            print("Couldn't parse " + classname)
            print(ex)

def read(filename="docs_utf-8.json"):
    items_by_classname = {}
    recipes_by_classname = {}
    buildings_power = {}
    variable_buildings = set()

    recipes_to_process = []

    with open(filename, "rb") as f:
        for record in ijson.items(f, "item"):
            native_class = record["NativeClass"]
            if "FGResourceDescriptor" in native_class:
                process_items(record["Classes"], items_by_classname, "Resource")
            elif "FGRecipe" in native_class:
                recipes_to_process.append(record["Classes"])
            elif "FGBuildableManufacturer" in native_class:
                for building in record["Classes"]:
                    classname = building["ClassName"]
                    buildings_power[classname] = float(building["mPowerConsumption"])
                    if "VariablePower" in native_class:
                        variable_buildings.add(classname)
            elif "Descriptor" in native_class or "AmmoType" in native_class:
                # FGItemDescriptor and friends, ammo, consumables...
                process_items(record["Classes"], items_by_classname, "Item")

    for recipe_list in recipes_to_process:
        process_recipes(recipe_list, items_by_classname, recipes_by_classname,
                        buildings_power, variable_buildings)

    return items_by_classname, recipes_by_classname


if __name__ == "__main__":
    result = read()
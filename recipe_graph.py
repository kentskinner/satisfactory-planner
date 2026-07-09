# -*- coding: utf-8 -*-
"""
Builds a factory graph for a set of target products: each node is a factory
(one recipe, machines stacked vertically as needed), each edge is a belt from
a producing factory to a consuming one, weighted by throughput (items/min).

Extracted from curated_to_dot.py so it can be reused without side effects.
By default ambiguous recipe choices are resolved by taking the first
non-avoided option instead of prompting on stdin, and only basic (non
alternate) recipes are used.
"""
import math
from collections import defaultdict

import networkx as nx
import docs

# Preferred recipe (usually an alternate) for each item, chosen by hand.
PREFERRED_RECIPES = [
    ('Desc_SpaceElevatorPart_2_C', 'Recipe_Alternate_FlexibleFramework_C'),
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
    ('Desc_NonFissibleUranium_C', 'Recipe_NonFissileUranium_C'),
]

RECIPES_TO_AVOID = [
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


class RecipeChooser:
    def __init__(self, items, recipes, interactive=False, use_alternates=False):
        self.items = items
        self.recipes = recipes
        self.interactive = interactive
        self.use_alternates = use_alternates
        self.preferred = {}
        if use_alternates:
            for (item_id, recipe_id) in PREFERRED_RECIPES:
                if recipe_id in recipes:
                    self.preferred[item_id] = recipes[recipe_id]

    def is_allowed(self, recipe):
        # The avoid list belongs to the hand-curated alternates build.
        if self.use_alternates and recipe.id in RECIPES_TO_AVOID:
            return False
        if "Unpackage" in recipe.id:
            return False
        if recipe.duration <= 0:
            return False  # build gun recipe, not a factory
        if not self.use_alternates and recipe.id.startswith("Recipe_Alternate_"):
            return False
        return True

    def find_recipe_for(self, item):
        if item.id in self.preferred:
            return self.preferred[item.id]

        options = [r for r in self.recipes.values()
                   if self.is_allowed(r) and item in r.products]

        if len(options) == 0:
            return None

        # Prefer the recipe actually named after the item, then recipes
        # where the item is the main product rather than a byproduct.
        options.sort(key=lambda r: (r.name != item.name,
                                    r.products[0] != item,
                                    len(r.products), r.id))

        if len(options) > 1:
            if self.interactive:
                print("Which recipe for " + item.name + "?")
                for i in range(len(options)):
                    print("[" + str(i) + "] " + options[i].name)
                chosen = int(input())
            else:
                chosen = 0
                print("Ambiguous recipe for " + item.name +
                      ", picked " + options[0].name)
            self.preferred[item.id] = options[chosen]
            return options[chosen]

        return options[0]


# Fluid byproducts that nothing in the plan consumes must still go
# somewhere (in the game they back up and stall the producer). These
# recipes convert them into sinkable solids.
DISPOSAL_RECIPES = {
    "Desc_HeavyOilResidue_C": "Recipe_PetroleumCoke_C",
}

SINK_ID = "OUT_Sink"
WAREHOUSE_ID = "OUT_Warehouse"
PLANT_ID = "PLANT_Power"
EPS = 1e-9

FUEL_GENERATOR = {
    "label": "Fuel Generator",
    "mw": 250.0,           # produced per generator
    "fuel_item": "Desc_LiquidFuel_C",
    "fuel_per_min": 20.0,  # burned per generator
}


def build_factory_graph(outputs, interactive=False, use_alternates=False,
                        docs_file="docs_1.2_utf-8.json",
                        terminals=True,
                        dedicate_at_solid=600.0, dedicate_at_fluid=300.0,
                        recycle_byproducts=True, max_passes=5,
                        warehouse_outputs=None,
                        power_generator=FUEL_GENERATOR):
    """Returns a DiGraph of factories (recipes) for the given output items.

    outputs is {item_classname: items per minute}. Edges point from producing
    factory to consuming factory, with weight = total throughput in items/min
    and 'flows' = {(item name, form): rate} for the individual belts/pipes.
    Each factory node gets a 'machines' attribute: how many machines must be
    stacked to sustain the demanded rate.

    A consumer whose demand for an item reaches the dedicate_at threshold
    gets its own dedicated producer factory (placed near it later) instead
    of sharing the communal one; this cascades naturally to the dedicated
    factory's own big inputs. Pass dedicate_at_solid=None to disable.

    Raw resources (and items with no recipe) enter the grid through
    terminal nodes (type="terminal") - train stations or drone ports -
    and their total rates are stored in G.graph["raw_inputs"].

    Byproducts (Heavy Oil Residue from Plastic, Water from Aluminum Scrap,
    Dark Matter Residue from quantum encoding, Silica from Alumina...) are
    recycled: consumers draw from byproduct supply before new production is
    planned. Because byproduct supply only depends on main-chain demand this
    converges in a few passes. Surplus that nothing consumes is converted
    via DISPOSAL_RECIPES and/or belted to an AWESOME Sink terminal; fluid
    surplus with no disposal path gets a warning, because it would stall
    the factory in the game.

    warehouse_outputs is a second {item_classname: rate} dict of useful
    items (filters, ammo...) produced at fixed rates and belted to a
    warehouse terminal on the border.

    power_generator adds a power plant sized for the whole factory's MW
    draw; its fuel demand feeds back into the plan (more refineries mean
    more power, iterated to a fixed point). The plant's stats end up in
    G.graph["power_mw"] and G.graph["generators"].
    """
    items, recipes = docs.read(docs_file)
    chooser = RecipeChooser(items, recipes, interactive, use_alternates)

    def build_once(pool_seed, dispose):
        G = nx.DiGraph()
        machines = defaultdict(float)
        raw_inputs = defaultdict(float)
        node_mw = {}
        warned_cycles = set()
        # item_id -> [[producer_node_id, rate still available], ...]
        pool = {item_id: [[nid, rate] for (nid, rate) in entries]
                for item_id, entries in pool_seed.items()}
        byproducts = defaultdict(lambda: defaultdict(float))

        def dedicate_threshold(item):
            if item.form in ("RF_LIQUID", "RF_GAS"):
                return dedicate_at_fluid
            return dedicate_at_solid

        def node_id_for(base_id, item, rate, consumer_id):
            threshold = dedicate_threshold(item)
            if (threshold is not None and consumer_id is not None
                    and rate >= threshold):
                return base_id + "@" + consumer_id
            return base_id

        def add_flow(producer_id, consumer_id, item, rate):
            if consumer_id is None:
                return
            if not G.has_edge(producer_id, consumer_id):
                G.add_edge(producer_id, consumer_id, weight=0.0, flows={})
            edge = G[producer_id][consumer_id]
            edge["weight"] += rate
            flow_key = (item.name, item.form)
            edge["flows"][flow_key] = edge["flows"].get(flow_key, 0.0) + rate

        def draw_from_pool(item, rate, consumer_id):
            drawn = 0.0
            for entry in pool.get(item.id, []):
                take = min(entry[1], rate - drawn)
                if take <= EPS:
                    continue
                entry[1] -= take
                drawn += take
                add_flow(entry[0], consumer_id, item, take)
                if drawn >= rate - EPS:
                    break
            return drawn

        def require_raw(item, rate, consumer_id):
            raw_inputs[item.name] += rate
            if not terminals or consumer_id is None:
                return
            terminal_id = node_id_for("IN_" + item.id, item, rate, consumer_id)
            G.add_node(terminal_id, label=item.name + " IN", type="terminal")
            add_flow(terminal_id, consumer_id, item, rate)

        def require(item, rate, consumer_id, path):
            if rate <= EPS:
                return
            # Byproducts of other factories are free: use them first.
            if consumer_id is not None:
                rate -= draw_from_pool(item, rate, consumer_id)
                if rate <= EPS:
                    return
            # Mined/pumped resources come from outside the grid, even though
            # the docs contain converter recipes that would produce them.
            if item.type == "Resource":
                require_raw(item, rate, consumer_id)
                return
            recipe = chooser.find_recipe_for(item)
            if recipe is None:
                require_raw(item, rate, consumer_id)
                return
            if recipe.id in path:
                if recipe.id not in warned_cycles:
                    warned_cycles.add(recipe.id)
                    print("Recipe cycle at " + recipe.name + ", treating "
                          + item.name + " as a raw input")
                require_raw(item, rate, consumer_id)
                return

            per_machine_rate = (
                recipe.product_amounts[recipe.products.index(item)]
                * 60.0 / recipe.duration)
            machines_for_this = rate / per_machine_rate
            node_id = node_id_for(recipe.id, item, rate, consumer_id)
            machines[node_id] += machines_for_this
            node_mw[node_id] = recipe.power
            G.add_node(node_id, label=recipe.name, type="factory")
            add_flow(node_id, consumer_id, item, rate)

            for product, amount in zip(recipe.products,
                                       recipe.product_amounts):
                if product == item:
                    continue
                byproducts[product.id][node_id] += (
                    machines_for_this * amount * 60.0 / recipe.duration)

            for ingredient, amount in zip(recipe.ingredients,
                                          recipe.ingredient_amounts):
                ingredient_rate = (machines_for_this * amount
                                   * 60.0 / recipe.duration)
                require(ingredient, ingredient_rate, node_id,
                        path | {recipe.id})

        for item_id, rate in outputs.items():
            require(items[item_id], rate, None, frozenset())

        if warehouse_outputs:
            G.add_node(WAREHOUSE_ID, label="Warehouse OUT", type="terminal")
            for item_id, rate in warehouse_outputs.items():
                if item_id not in items:
                    print("WARNING: unknown warehouse item " + item_id)
                    continue
                require(items[item_id], rate, WAREHOUSE_ID, frozenset())

        generators = 0.0
        total_mw = 0.0
        if power_generator:
            # The fuel chain itself draws power, so iterate; refinery MW is
            # a sliver of total MW and this settles in two or three rounds.
            fuel_item = items[power_generator["fuel_item"]]
            for _ in range(8):
                total_mw = sum(count * node_mw.get(node_id, 0.0)
                               for node_id, count in machines.items())
                needed = total_mw / power_generator["mw"]
                extra_fuel = (needed - generators) * power_generator["fuel_per_min"]
                if extra_fuel <= 0.01:
                    break
                require(fuel_item, extra_fuel, PLANT_ID, frozenset())
                generators = needed
            G.add_node(PLANT_ID, label=power_generator["label"],
                       type="factory")
            machines[PLANT_ID] = generators

        if dispose:
            if recycle_byproducts:
                surplus = {item_id: [e for e in entries if e[1] > 1e-6]
                           for item_id, entries in pool.items()}
            else:
                surplus = {item_id: [[nid, r] for nid, r in per_node.items()]
                           for item_id, per_node in byproducts.items()}
            for item_id, entries in sorted(surplus.items()):
                total = sum(e[1] for e in entries)
                if total <= 1e-6:
                    continue
                item = items[item_id]
                disposal_id = DISPOSAL_RECIPES.get(item_id)
                if disposal_id and disposal_id in recipes:
                    recipe = recipes[disposal_id]
                    idx = recipe.ingredients.index(item)
                    eaten_per_machine = (recipe.ingredient_amounts[idx]
                                         * 60.0 / recipe.duration)
                    n = total / eaten_per_machine
                    G.add_node(recipe.id, label=recipe.name, type="factory")
                    machines[recipe.id] += n
                    node_mw[recipe.id] = recipe.power
                    for entry in entries:
                        add_flow(entry[0], recipe.id, item, entry[1])
                    for product, amount in zip(recipe.products,
                                               recipe.product_amounts):
                        product_rate = n * amount * 60.0 / recipe.duration
                        if product.form == "RF_SOLID":
                            G.add_node(SINK_ID, label="Sink OUT",
                                       type="terminal")
                            add_flow(recipe.id, SINK_ID, product,
                                     product_rate)
                        else:
                            print("WARNING: disposal of " + item.name
                                  + " makes fluid " + product.name)
                    print("disposing %.1f/min surplus %s via %s -> sink" %
                          (total, item.name, recipe.name))
                elif item.form == "RF_SOLID":
                    G.add_node(SINK_ID, label="Sink OUT", type="terminal")
                    for entry in entries:
                        add_flow(entry[0], SINK_ID, item, entry[1])
                    print("sinking %.1f/min surplus %s" % (total, item.name))
                else:
                    print(("WARNING: %.1f/min of %s has nowhere to go "
                           "(fluid, no disposal recipe) - the factory "
                           "would stall in game") % (total, item.name))

        for node_id, count in machines.items():
            G.nodes[node_id]["machines_exact"] = count
            G.nodes[node_id]["machines"] = math.ceil(count - 1e-9)
            G.nodes[node_id]["mw"] = count * node_mw.get(node_id, 0.0)

        G.graph["raw_inputs"] = dict(raw_inputs)
        G.graph["power_mw"] = total_mw
        G.graph["generators"] = math.ceil(generators - 1e-9)
        return G, raw_inputs, byproducts, pool

    def merge_seed(byproducts):
        return {item_id: sorted(per_node.items())
                for item_id, per_node in byproducts.items()}

    # Byproduct supply is driven by main-chain demand, which recycling
    # barely changes, so this fixed point settles almost immediately.
    pool_seed = {}
    if recycle_byproducts:
        previous_raw = None
        for _ in range(max_passes):
            _, raw_inputs, byproducts, _ = build_once(pool_seed,
                                                      dispose=False)
            pool_seed = merge_seed(byproducts)
            if previous_raw is not None and all(
                    abs(raw_inputs.get(k, 0.0) - previous_raw.get(k, 0.0)) < 0.5
                    for k in set(raw_inputs) | set(previous_raw)):
                break
            previous_raw = raw_inputs

    G, raw_inputs, byproducts, pool = build_once(pool_seed, dispose=True)

    if recycle_byproducts:
        for item_id, entries in sorted(pool_seed.items()):
            seeded = sum(rate for _, rate in entries)
            left = sum(e[1] for e in pool.get(item_id, []))
            if seeded - left > 0.05:
                print("recycled %.1f/min of byproduct %s" %
                      (seeded - left, items[item_id].name))

    return G


def scale_graph(G, factor):
    """Scales all rates in the graph by factor (production is linear)."""
    for _, data in G.nodes(data=True):
        data["machines"] = math.ceil(data["machines_exact"] * factor - 1e-9)
    for _, _, data in G.edges(data=True):
        data["weight"] *= factor
        data["flows"] = {k: r * factor for k, r in data["flows"].items()}
    G.graph["raw_inputs"] = {k: r * factor
                             for k, r in G.graph["raw_inputs"].items()}

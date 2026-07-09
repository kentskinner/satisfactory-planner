# -*- coding: utf-8 -*-
"""
Plan a factory that produces the Phase 5 space elevator parts (everything
needed to finish the game), as fast as possible subject to:
  - at most one Mk6 belt (or Mk2 pipe) per factory-to-factory connection
  - raw resource use within a budgeted share of what the map can supply
Then place the factories on a grid minimizing total belt length and draw it.
"""
import math

from recipe_graph import build_factory_graph
from grid_placement import place_on_grid, total_belt_length, plot_placement
from belt_routing import route_belts, plot_routing, METERS_PER_DEPTH

BELT_CAP = 1200.0   # Mk6 belt, items/min
PIPE_CAP = 600.0    # Mk2 pipe, m3/min

# Machines are stamped down in blueprint groups, Simpletown-style 1x4
# stacks. A stamp costs the placement plus belt/pipe/power hookups and
# the vertical belts between floors.
MACHINES_PER_BLUEPRINT = 4
BUILD_MINUTES_PER_BLUEPRINT = 4.0
BUILD_MINUTES_PER_MACHINE = BUILD_MINUTES_PER_BLUEPRINT / MACHINES_PER_BLUEPRINT

# Maximum extraction for the whole map (satisfactory.wiki.gg: Miner Mk3,
# max overclock, Mk6 belts) and the share of it this factory may use.
RESOURCE_BUDGET_SHARE = 0.2
MAP_MAX_EXTRACTION = {
    "Iron Ore": 92100,
    "Copper Ore": 36900,
    "Limestone": 69300,
    "Coal": 42300,
    "Caterium Ore": 15000,
    "Raw Quartz": 13500,
    "Sulfur": 10800,
    "Bauxite": 12300,
    "Uranium": 2100,
    "SAM": 10200,
    "Crude Oil": 12600,
    "Nitrogen Gas": 12000,
    # Water is effectively unlimited.
}

# Project Assembly Phase 5: total parts required to finish the game.
PHASE_5 = {
    "Desc_SpaceElevatorPart_9_C": ("Nuclear Pasta", 1000),
    "Desc_SpaceElevatorPart_10_C": ("Biochemical Sculptor", 1000),
    "Desc_SpaceElevatorPart_12_C": ("AI Expansion Server", 256),
    "Desc_SpaceElevatorPart_11_C": ("Ballistic Warp Drive", 200),
}

# Useful items, made at a steady trickle and belted to a warehouse
# terminal. These don't scale with the phase 5 plan.
WAREHOUSE = {
    "Desc_Filter_C": 2,             # Gas Filter
    "Desc_HazmatFilter_C": 1,       # Iodine-Infused Filter
    "Desc_CartridgeStandard_C": 10, # Rifle Ammo
    "Desc_NobeliskExplosive_C": 1,  # Nobelisk
    "Desc_Fuel_C": 2,               # Packaged Fuel (jetpack)
}


def limiting_scale(G):
    """How much the unit-rate plan can be scaled up before the resource
    budget is hit. Belts and pipes may run in parallel, so they don't
    limit the rate; they only add cost. Returns (scale, what binds)."""
    best = (float("inf"), "nothing")
    for name, rate in G.graph["raw_inputs"].items():
        limit = MAP_MAX_EXTRACTION.get(name)
        if limit is None:
            continue
        budget = limit * RESOURCE_BUDGET_SHARE
        if budget / rate < best[0]:
            best = (budget / rate, "map supply of " + name)
    return best


def assign_belt_counts(G):
    """Sets each edge's weight to the number of parallel Mk6 belts / Mk2
    pipes needed to carry its flows: the physical cost of distance."""
    for u, v, data in G.edges(data=True):
        belts = 0
        for (name, form), rate in data["flows"].items():
            cap = PIPE_CAP if form in ("RF_LIQUID", "RF_GAS") else BELT_CAP
            belts += math.ceil(rate / cap - 1e-9)
        data["belts"] = belts
        data["weight"] = belts


# Build at rates proportional to the required amounts (1000 -> 1.0/min),
# pick the scale minimizing total game-completion time (build + run), then
# rebuild the real plan at full rate -- with input terminals and dedicated
# factories for large flows, both of which need the absolute rates.
unit_outputs = {item: amount / 1000.0
                for item, (name, amount) in PHASE_5.items()}
probe = build_factory_graph(unit_outputs, terminals=False,
                            dedicate_at_solid=None, dedicate_at_fluid=None)
budget_scale, bound_by = limiting_scale(probe)

# Total time is (minutes/machine * machines/scale) * s + run_coeff / s,
# minimized where build time equals run time.
machines_per_scale = sum(d.get("machines_exact", 0.0)
                         for _, d in probe.nodes(data=True))
run_coeff = next(amount / unit_outputs[item]
                 for item, (name, amount) in PHASE_5.items())
optimal_scale = math.sqrt(
    run_coeff / (BUILD_MINUTES_PER_MACHINE * machines_per_scale))
scale = min(optimal_scale, budget_scale)

outputs = {item: rate * scale for item, rate in unit_outputs.items()}
G = build_factory_graph(outputs, warehouse_outputs=WAREHOUSE)
assign_belt_counts(G)

# Quantize each stack to whole blueprint stamps; the last stamp of a
# stack may run partly idle (or underclocked).
total_stamps = 0
for node, d in G.nodes(data=True):
    if d.get("type") == "terminal":
        continue
    d["stamps"] = max(1, math.ceil(
        d["machines_exact"] / MACHINES_PER_BLUEPRINT - 1e-9))
    total_stamps += d["stamps"]

terminal_count = sum(1 for _, d in G.nodes(data=True)
                     if d.get("type") == "terminal")

print()
if optimal_scale <= budget_scale:
    print("scale factor %.2f (build/run optimum at %.1f min/machine; "
          "resource cap would be %.1f)" %
          (scale, BUILD_MINUTES_PER_MACHINE, budget_scale))
else:
    print("scale factor %.2f, limited by %s (build/run optimum wanted %.2f)" %
          (scale, bound_by, optimal_scale))
total_machines = sum(d.get("machines", 0) for _, d in G.nodes(data=True))
total_belts = sum(d["belts"] for _, _, d in G.edges(data=True))
print("%d factories (%d machines, %d blueprint stamps of %d), %d input terminals," %
      (len(G) - terminal_count, total_machines, total_stamps,
       MACHINES_PER_BLUEPRINT, terminal_count))
print("%d connections (%d physical belts/pipes)" %
      (G.number_of_edges(), total_belts))
print("power: %.0f MW from %d fuel generators" %
      (G.graph["power_mw"], G.graph["generators"]))
print("hungriest factories:")
for node, d in sorted(G.nodes(data=True), key=lambda nd: -nd[1].get("mw", 0))[:5]:
    print("  %6.0f MW  %s x%d" % (d["mw"], d["label"], d["machines"]))
print()
print("widest connections:")
for u, v, d in sorted(G.edges(data=True), key=lambda e: -e[2]["belts"])[:8]:
    print("  %2d parallel  %s -> %s (%.0f/min)" %
          (d["belts"], G.nodes[u]["label"], G.nodes[v]["label"],
           sum(d["flows"].values())))
print()
minutes = None
for item, (name, amount) in PHASE_5.items():
    rate = unit_outputs[item] * scale
    minutes = amount / rate
    print("  %6.2f/min  %s" % (rate, name))
build_minutes = total_stamps * BUILD_MINUTES_PER_BLUEPRINT
print("build %.1f h (%d stamps at %.0f min) + run %.1f h = %.1f h to finish"
      " the game" %
      (build_minutes / 60.0, total_stamps, BUILD_MINUTES_PER_BLUEPRINT,
       minutes / 60.0, (build_minutes + minutes) / 60.0))
print()
print("raw inputs (vs %d%% map budget):" % (RESOURCE_BUDGET_SHARE * 100))
for name, rate in sorted(G.graph["raw_inputs"].items(),
                         key=lambda kv: -kv[1]):
    limit = MAP_MAX_EXTRACTION.get(name)
    if limit:
        print("  %8.1f/min  %-15s (%.0f%% of budget)" %
              (rate, name, 100.0 * rate / (limit * RESOURCE_BUDGET_SHARE)))
    else:
        print("  %8.1f/min  %s" % (rate, name))
print()
for node, data in G.nodes(data=True):
    if data.get("type") == "terminal":
        continue
    print("  x%-4d %s" % (data["machines"], data["label"]))

terminals = {n for n, d in G.nodes(data=True) if d.get("type") == "terminal"}
placement = place_on_grid(G, seed=42, border_nodes=terminals)
plot_placement(G, placement,
               title="Phase 5 factory (%d machines in %d stacks)" %
                     (total_machines, len(G)),
               filename="grid_placement.png",
               show=False)

strands, stats = route_belts(G, placement)
print()
print("logistics layer: %d E-W depth(s) + %d N-S depth(s) = %d layers"
      " x %.0f m = %.0f m deep" %
      (stats["h_depths"], stats["v_depths"], stats["layers"],
       METERS_PER_DEPTH, stats["height_m"]))
print("busiest channels: %d belts in a row, %d in a column; %d belt strands"
      % (stats["busiest_row"], stats["busiest_col"], stats["strands"]))
plot_routing(G, placement, strands, stats,
             title="Logistics layer (%d layers, %.0f m deep)" %
                   (stats["layers"], stats["height_m"]),
             filename="grid_routing.png")

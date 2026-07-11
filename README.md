# Satisfactory Factory Planner

> **Status: working experiment, shelved at a good stopping point.**
> This is research code exploring the *planning problem* — placement,
> routing, and scheduling — not a packaged tool. Everything described
> below runs and produces the outputs shown, but expect hardcoded paths
> and a script-driven workflow, and the plan has not been verified inside
> the game. If you want an interactive production calculator, use
> [Satisfactory Tools](https://www.satisfactorytools.com/) or
> [Satisfactory Calculator](https://satisfactory-calculator.com/); this
> project tackles the layout and build-scheduling questions those don't.

A planner that designs a complete endgame factory for
[Satisfactory](https://www.satisfactorygame.com/): what to build, how many
machines, where to place them on a grid, and how to route every belt through
an underground logistics layer — optimized for **total game-completion time**
(time spent building + time spent waiting for parts).

Given the game's own data files and a goal ("produce the Phase 5 space
elevator parts"), it outputs a buildable plan:

```
scale factor 2.00 (build/run optimum at 1.0 min/machine; resource cap would be 2.4)
83 factories (555 machines, 183 blueprint stamps of 4), 18 input terminals
power: 11864 MW from 48 fuel generators
build 12.2 h (183 stamps at 4 min) + run 8.3 h = 20.5 h to finish the game
logistics layer: 2 E-W depths + 2 N-S depths = 4 layers x 2 m = 8 m deep
```

| Factory placement | Underground belt routing |
|---|---|
| ![placement](grid_placement.png) | ![routing](grid_routing.png) |

## How it works

The problem decomposes into four classic optimization problems in disguise:

1. **Demand propagation** (`recipe_graph.py`) — parse recipes from the
   game's `Docs.json`, propagate target output rates down the ingredient
   tree to get machine counts and belt flow rates. Byproducts (which would
   physically stall the factory if ignored — fluid backpressure is real)
   are recycled via a fixed-point iteration; surplus is converted and sunk.
   Large flows get dedicated vertical supply chains; raw ores enter through
   border terminals (train stations), split across multiple entry points.

2. **Placement** (`grid_placement.py`) — factories stack vertically, so
   each occupies one grid cell and placement becomes VLSI cell placement /
   quadratic assignment: minimize total (physical belt count × Manhattan
   distance) by simulated annealing with incremental cost evaluation.
   Input terminals are constrained to the grid border.

3. **Belt routing** (`belt_routing.py`) — every belt runs as an L through
   the layer below the ground plane. Borrowing HV-routing from PCB design,
   east–west legs live at different depths than north–south legs, so
   crossings never collide; only same-channel overlaps compete, spreading
   into side-by-side lanes before going deeper. The busiest channel sets
   the layer height (8 m for the current plan).

4. **Scale optimization** (`grid_main.py`) — completion time is
   `build_minutes·s + run_minutes/s`, minimized where build time equals
   remaining run time (at 1 min/machine the optimum is ~2× base scale;
   the map's resource budget only binds if you can build faster than
   ~13 s/machine). Power is planned in the same loop: a fuel-generator
   plant sized by fixed point, whose refinery chain feeds back into the
   demand graph.

Everything derives from the game's own `CommunityResources/Docs/en-US.json`
(Satisfactory 1.2), so recipe changes just need a re-run.

## Running it

```
python -m venv .venv
.venv/Scripts/pip install networkx matplotlib ijson
# copy Docs/en-US.json from the game install, convert UTF-16 -> UTF-8
# as docs_1.2_utf-8.json (see docs.py)
.venv/Scripts/python grid_main.py
```

Outputs `grid_placement.png`, `grid_routing.png`, and a console report
(machine list, raw-input bill, power, widest belts, completion time).
Tunables at the top of `grid_main.py`: target outputs, warehouse items,
belt/pipe capacities, resource budget share, blueprint size and build speed.

## History and attribution

This project has two distinct layers, and I want to be transparent about
which is which.

**2023 (my original work):** parsing Satisfactory's `Docs.json`
(`docs.py`), building recipe dependency graphs with curated alternate
recipes and exporting to Gephi/Graphviz (`curated_to_dot.py`,
`recipes_networkx.py`), and optimizing factory placement on the real game
map against resource node locations (`factory_location.py`, `main.py`,
`map_visualization.py`).

**2026 (built with [Claude Code](https://claude.com/claude-code)):** the
grid planner described above — demand propagation with byproduct recycling,
the annealing placement, HV belt routing, power planning, and the
completion-time optimizer — was designed and implemented across pair
programming sessions with Claude (Anthropic's coding agent), building on
the 2023 parsing work. The problem framing, design decisions, and "what
should it optimize for" came out of the conversation; the code was largely
written by the agent, reviewed and directed by me. `IDEAS.md` collects
possible future directions (Somersloop allocation, multi-phase build
ordering, 3D visualization).

Not affiliated with Coffee Stain Studios. Game data belongs to them.

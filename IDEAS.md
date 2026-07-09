# Satisfactory Planner — Ideas

## Correctness gaps (these would break the plan in-game)

- **Byproduct handling.** The planner currently ignores byproducts, but in the
  game they cause *backpressure*: the basic Plastic recipe emits Heavy Oil
  Residue and Aluminum Scrap emits Water — if nothing consumes them, the
  refinery fills up and the whole chain stalls. Recycling them (residue → fuel,
  water → back into alumina) is a correctness feature, not just an efficiency
  win. Makes the graph cyclic, so needs a small flow-balancing solver instead
  of tree recursion.
- **Power.** ~1,000 machines is a serious power bill. The docs have per-building
  consumption, so the plan could print its MW total and optionally add
  generator/fuel chains to the grid.

## Planner features

- Make reasonable numbers of useful items like gas filters, ammo, etc. Bonus
  for routing them to a single "warehouse" location (though with the
  Dimensional Depot a physical warehouse may not matter — the depot uploads
  from anywhere, so a warehouse is mostly aesthetic/pre-depot).
- **Optimize for game completion time** — balance time to *produce* the parts
  against time to *build* the factory. This is a real optimization knob we
  already half-have: total time = build_time(machines) + parts/rate(scale).
  A smaller factory builds faster but runs longer; the scale factor currently
  maxes out the resource budget, but it could instead minimize that sum
  (needs an estimate of build-minutes per machine, including its share of
  belts and terminals).
- **Alternate recipes.** Rebuild the plan from a file listing the alternates
  you actually own. Then *value of information*: for each unowned alternate,
  rerun the planner with it enabled and rank by completion-time saved —
  a shopping list for hard-drive hunting. Optimal stopping falls out: stop
  hunting when expected time saved per drive < time to find and scan one.
- Should factories occupy more than one horizontal cell sometimes?
  *Probably avoid: variable footprints turn placement into rectangle packing
  (much harder, and incremental cost updates get ugly). The current dodge —
  one cell horizontally, unlimited vertically — is doing a lot of work.
  If a stack gets absurd (×50 smelters), lowering the dedicate threshold
  splits it into several cells naturally.*

## Layout & logistics

- **Stack different types of factories** (3D placement)? Belts in the sky —
  limited belt angles, but it would look amazing: a 3D city of factories.
  *Natural extension: placement on (x, y, z) with Manhattan distance; the
  annealer barely changes. Vertical belt runs are actually easier underground
  than in the sky (lifts exist now).*
- How tall should the logistics area below the factories be?
  *Answered by `belt_routing.py`: belts route L-shaped, E-W legs at different
  depths than N-S legs (crossings never collide), 6 lanes side by side per
  2 m depth. For the current plan: 2 E-W depths + 2 N-S depths = **8 m deep**,
  busiest channel 8 belts. See grid_routing.png.*
- Do trucks, fluid trucks, trains, drones matter in a megafactory?
  *Inside the grid: no — belts beat everything at these distances. At the
  border: yes, that's what the input terminals model. Choosing the mode per
  terminal (train for 5-belt copper, drone for 60/min caterium) would make
  the terminal list directly buildable.*
- **Underground belt routing** — the deferred milestone: compute actual
  axis-aligned paths in the logistics layer, assign each belt a depth so
  crossings never collide. Output per-belt build instructions.

## Visualization

- Stretch goal: **3D visualization**, buildings decorated in different ways,
  so it looks like a futuristic city. *Plausible path: export the placement
  to glTF or three.js — boxes with heights = stack height already look like
  a skyline; the underground layer renders as a circuit board beneath.*

## Reality check

- At what point is this "good enough" to start Satisfactory and verify?
  *Suggested first test, before trusting the whole plan: build ONE dedicated
  chain in-game — e.g. the Iron Ingot block (Iron Ore IN → ×24 smelters →
  consumers) — and check machine counts, belt widths, and that nothing
  starves or backs up. The two correctness gaps above (byproducts, power)
  are the things most likely to bite; fix those before a full build attempt.*
- Have to actually play to make sure the machine counts and recipes match
  Satisfactory 1.2 reality (docs parsing looks right, but the game is the
  ground truth).

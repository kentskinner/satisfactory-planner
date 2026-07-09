# -*- coding: utf-8 -*-
"""
Routes the belts of a placed factory through the logistics layer below the
ground plane, and works out how deep that layer has to be.

Every belt runs as an L: drop at the producer, one horizontal (east-west)
leg, one vertical (north-south) leg, rise at the consumer. All E-W legs
live at different depths than all N-S legs, so belts that *cross* can never
collide -- only belts sharing a row (or column) channel can. A channel fits
LANES_PER_DEPTH belts side by side at one depth; overlap beyond that pushes
belts one depth (2 m) further down. So the layer height is
(E-W depths + N-S depths) * 2 m, driven by the busiest channel.
"""
from collections import defaultdict

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch

LANES_PER_DEPTH = 6   # belts side by side in one channel at one depth
                      # (~24 m cell, ~12 m corridor, 2 m belt spacing)
METERS_PER_DEPTH = 2.0


def _peak(coverage_line, a, b):
    return max(coverage_line[a:b + 1]) if b >= a else 0


def _bump(coverage_line, a, b, k):
    for i in range(a, b + 1):
        coverage_line[i] += k


def _assign_slots(occupied, a, b, k):
    """First-fit: k free slots for interval [a, b] among already-routed
    intervals of this channel. Slot s = depth s//lanes, lane s%lanes."""
    slots = []
    s = 0
    while len(slots) < k:
        if all(o_slot != s or o_b < a or b < o_a
               for (o_a, o_b, o_slot) in occupied):
            slots.append(s)
        s += 1
    for slot in slots:
        occupied.append((a, b, slot))
    return slots


def route_belts(G, placement, lanes_per_depth=LANES_PER_DEPTH):
    """Returns (strands, stats). Each strand is one physical belt:
    dict with hleg=(row, x1, x2, slot) and/or vleg=(col, y1, y2, slot),
    plus start/end cells. Long belts are routed first (they have the
    least routing freedom and clog channels the most)."""
    side = max(max(c) for c in placement.values()) + 1
    h_coverage = [[0] * side for _ in range(side)]  # [row][x]
    v_coverage = [[0] * side for _ in range(side)]  # [col][y]
    h_occupied = defaultdict(list)  # row -> [(x1, x2, slot)]
    v_occupied = defaultdict(list)  # col -> [(y1, y2, slot)]
    strands = []

    def edge_length(e):
        (x1, y1), (x2, y2) = placement[e[0]], placement[e[1]]
        return abs(x1 - x2) + abs(y1 - y2)

    edges = [(u, v, d) for u, v, d in G.edges(data=True) if u != v]
    edges.sort(key=edge_length, reverse=True)

    for u, v, data in edges:
        (x1, y1), (x2, y2) = placement[u], placement[v]
        k = data.get("belts", 1)
        xa, xb = min(x1, x2), max(x1, x2)
        ya, yb = min(y1, y2), max(y1, y2)

        if y1 == y2 and x1 == x2:
            continue
        if y1 == y2:
            orient = "HV"       # horizontal only
        elif x1 == x2:
            orient = "VH"       # vertical only
        else:
            # Route through whichever bend keeps peak congestion lowest.
            after_hv = max(_peak(h_coverage[y1], xa, xb),
                           _peak(v_coverage[x2], ya, yb))
            after_vh = max(_peak(v_coverage[x1], ya, yb),
                           _peak(h_coverage[y2], xa, xb))
            orient = "HV" if after_hv <= after_vh else "VH"

        if orient == "HV":
            h_row, v_col = y1, x2
        else:
            h_row, v_col = y2, x1
        h_leg = None if x1 == x2 else (h_row, xa, xb)
        v_leg = None if y1 == y2 else (v_col, ya, yb)

        if h_leg:
            _bump(h_coverage[h_leg[0]], h_leg[1], h_leg[2], k)
        if v_leg:
            _bump(v_coverage[v_leg[0]], v_leg[1], v_leg[2], k)
        h_slots = (_assign_slots(h_occupied[h_leg[0]], h_leg[1], h_leg[2], k)
                   if h_leg else [None] * k)
        v_slots = (_assign_slots(v_occupied[v_leg[0]], v_leg[1], v_leg[2], k)
                   if v_leg else [None] * k)

        for h_slot, v_slot in zip(h_slots, v_slots):
            strands.append(dict(start=(x1, y1), end=(x2, y2), orient=orient,
                                h_leg=h_leg, h_slot=h_slot,
                                v_leg=v_leg, v_slot=v_slot))

    def depths(slots):
        used = [s for s in slots if s is not None]
        return (max(used) // lanes_per_depth + 1) if used else 0

    stats = {
        "h_depths": depths([s["h_slot"] for s in strands]),
        "v_depths": depths([s["v_slot"] for s in strands]),
        "busiest_row": max((max(line) for line in h_coverage), default=0),
        "busiest_col": max((max(line) for line in v_coverage), default=0),
        "strands": len(strands),
    }
    stats["layers"] = stats["h_depths"] + stats["v_depths"]
    stats["height_m"] = stats["layers"] * METERS_PER_DEPTH
    return strands, stats


def plot_routing(G, placement, strands, stats, title=None, filename=None,
                 lanes_per_depth=LANES_PER_DEPTH):
    side = max(max(c) for c in placement.values()) + 1
    fig, ax = plt.subplots(figsize=(max(8, side * 1.1), max(8, side * 1.1)))
    colors = plt.cm.tab10.colors

    def lane_offset(slot):
        return (slot % lanes_per_depth - (lanes_per_depth - 1) / 2.0) * 0.09

    def depth_of(slot, vertical):
        d = slot // lanes_per_depth
        return d + stats["h_depths"] if vertical else d

    def draw(x_from, y_from, x_to, y_to, slot, vertical):
        ax.plot([x_from, x_to], [y_from, y_to],
                color=colors[depth_of(slot, vertical) % 10],
                linewidth=0.8, alpha=0.8, zorder=1)

    for s in strands:
        (x1, y1), (x2, y2) = s["start"], s["end"]
        oh = lane_offset(s["h_slot"]) if s["h_slot"] is not None else 0.0
        ov = lane_offset(s["v_slot"]) if s["v_slot"] is not None else 0.0
        if s["h_leg"] and s["v_leg"]:
            h_row = s["h_leg"][0] + oh
            v_col = s["v_leg"][0] + ov
            if s["orient"] == "HV":   # along source row, then dest column
                draw(x1, h_row, v_col, h_row, s["h_slot"], False)
                draw(v_col, h_row, v_col, y2, s["v_slot"], True)
            else:                     # down source column, then dest row
                draw(v_col, y1, v_col, h_row, s["v_slot"], True)
                draw(v_col, h_row, x2, h_row, s["h_slot"], False)
        elif s["h_leg"]:
            h_row = s["h_leg"][0] + oh
            draw(x1, h_row, x2, h_row, s["h_slot"], False)
        elif s["v_leg"]:
            v_col = s["v_leg"][0] + ov
            draw(v_col, y1, v_col, y2, s["v_slot"], True)

    for node, (x, y) in placement.items():
        terminal = G.nodes[node].get("type") == "terminal"
        ax.add_patch(FancyBboxPatch((x - 0.22, y - 0.22), 0.44, 0.44,
                                    boxstyle="round,pad=0.02",
                                    facecolor="#cdeccd" if terminal else "#ffe9a8",
                                    edgecolor="#3a7d3a" if terminal else "#886600",
                                    zorder=2))

    handles = []
    for d in range(stats["layers"]):
        direction = "E-W" if d < stats["h_depths"] else "N-S"
        handles.append(Line2D([], [], color=colors[d % 10],
                              label="%s at -%d m" %
                                    (direction, (d + 1) * METERS_PER_DEPTH)))
    ax.legend(handles=handles, loc="upper right", fontsize=7)

    ax.set_xlim(-1, side)
    ax.set_ylim(-1, side)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.set_xticks(range(side))
    ax.set_yticks(range(side))
    ax.grid(color="#dddddd", linewidth=0.5)
    if title:
        ax.set_title(title)
    if filename:
        fig.savefig(filename, dpi=150, bbox_inches="tight")
        print("saved " + filename)
    plt.close(fig)

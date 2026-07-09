# -*- coding: utf-8 -*-
"""
Places factories on a grid so that total belt length is minimized.

Factories are all the same size and sit on grid cells (the cell spacing
leaves room for roads). Belts run in a layer below the ground plane and can
pass over/under each other freely, so crossings are free and the objective
is just total weighted Manhattan distance between connected factories.

This is the classic quadratic assignment / VLSI placement problem, solved
here with simulated annealing over swap moves.
"""
import math
import random
import textwrap

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def manhattan(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def total_belt_length(G, placement):
    return sum(data.get("weight", 1.0) * manhattan(placement[u], placement[v])
               for u, v, data in G.edges(data=True) if u != v)


def place_on_grid(G, slack=1.6, iterations=300_000, seed=None, verbose=True,
                  border_nodes=None):
    """Assign each node of G to a distinct grid cell, minimizing total
    weighted Manhattan belt length. Returns {node: (col, row)}.

    slack > 1 leaves empty cells, which gives the annealer room to move
    factories around instead of only swapping them.

    Nodes in border_nodes (input terminals - trains and roads arrive from
    outside) are only allowed on the outer ring of the grid.
    """
    rng = random.Random(seed)
    border_nodes = border_nodes or set()
    nodes = list(G.nodes)
    n = len(nodes)
    side = math.ceil(math.sqrt(n * slack))
    while border_nodes and 4 * (side - 1) < 1.5 * len(border_nodes):
        side += 1

    def is_border(cell):
        return (cell[0] in (0, side - 1)) or (cell[1] in (0, side - 1))

    cells = [(x, y) for x in range(side) for y in range(side)]
    border_cells = [c for c in cells if is_border(c)]
    inner_cells = [c for c in cells if not is_border(c)]
    rng.shuffle(border_cells)
    rng.shuffle(inner_cells)

    placement = {}
    for node in nodes:
        if node in border_nodes:
            placement[node] = border_cells.pop()
    spare = inner_cells + border_cells
    rng.shuffle(spare)
    for node in nodes:
        if node not in border_nodes:
            placement[node] = spare.pop()

    occupant = {cell: None for cell in cells}
    for node, cell in placement.items():
        occupant[cell] = node

    # Undirected weighted adjacency, self-loops dropped (they cost nothing).
    neighbours = {node: [] for node in nodes}
    for u, v, data in G.edges(data=True):
        if u == v:
            continue
        w = data.get("weight", 1.0)
        neighbours[u].append((v, w))
        neighbours[v].append((u, w))

    def move_delta(node, old_cell, new_cell, ignore):
        delta = 0.0
        for nbr, w in neighbours[node]:
            if nbr == ignore:
                continue  # distance between the two swapped nodes is unchanged
            delta += w * (manhattan(new_cell, placement[nbr])
                          - manhattan(old_cell, placement[nbr]))
        return delta

    cost = total_belt_length(G, placement)
    initial_cost = cost
    best_cost = cost
    best_placement = dict(placement)

    # Geometric cooling from roughly the grid diameter down to ~0.01,
    # scaled by the typical edge weight so acceptance probabilities are
    # sensible whether weights are ~1 or ~hundreds of items/min.
    weights = [w for _, edges in neighbours.items() for _, w in edges]
    avg_weight = sum(weights) / len(weights) if weights else 1.0
    t_start = 2.0 * side * avg_weight
    t_end = 0.01 * avg_weight
    alpha = (t_end / t_start) ** (1.0 / iterations)
    temperature = t_start

    all_cells = list(occupant.keys())

    for step in range(iterations):
        a = nodes[rng.randrange(n)]
        cell_a = placement[a]
        cell_b = all_cells[rng.randrange(len(all_cells))]
        if cell_a == cell_b:
            temperature *= alpha
            continue
        b = occupant[cell_b]  # may be None (empty cell)
        if a in border_nodes and not is_border(cell_b):
            temperature *= alpha
            continue
        if b is not None and b in border_nodes and not is_border(cell_a):
            temperature *= alpha
            continue

        delta = move_delta(a, cell_a, cell_b, b)
        if b is not None:
            delta += move_delta(b, cell_b, cell_a, a)

        if delta <= 0 or rng.random() < math.exp(-delta / temperature):
            placement[a] = cell_b
            occupant[cell_b] = a
            occupant[cell_a] = b
            if b is not None:
                placement[b] = cell_a
            cost += delta
            if cost < best_cost:
                best_cost = cost
                best_placement = dict(placement)

        temperature *= alpha

    if verbose:
        print("grid %dx%d, %d factories, %d belts" %
              (side, side, n, G.number_of_edges()))
        print("weighted belt length: %.0f (started at %.0f)" %
              (best_cost, initial_cost))

    return best_placement


def plot_placement(G, placement, title=None, filename=None, show=True):
    n = len(placement)
    side = max(max(c) for c in placement.values()) + 1
    fig, ax = plt.subplots(figsize=(max(8, side * 1.1), max(8, side * 1.1)))

    max_weight = max((d.get("weight", 1.0) for u, v, d in G.edges(data=True)
                      if u != v), default=1.0)

    for u, v, data in G.edges(data=True):
        if u == v:
            continue
        x1, y1 = placement[u]
        x2, y2 = placement[v]
        w = data.get("weight", 1.0)
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", color="#4477aa",
                                    alpha=0.6, shrinkA=14, shrinkB=14,
                                    linewidth=0.4 + 3.0 * w / max_weight))
        belts = data.get("belts", 1)
        if belts > 1:
            ax.text((x1 + x2) / 2.0, (y1 + y2) / 2.0, str(belts),
                    ha="center", va="center", fontsize=6, color="#224488",
                    bbox=dict(boxstyle="circle,pad=0.1", facecolor="white",
                              edgecolor="#4477aa", linewidth=0.5))

    for node, (x, y) in placement.items():
        if G.nodes[node].get("type") == "terminal":
            face, edge = "#cdeccd", "#3a7d3a"
        else:
            face, edge = "#ffe9a8", "#886600"
        ax.add_patch(FancyBboxPatch((x - 0.32, y - 0.32), 0.64, 0.64,
                                    boxstyle="round,pad=0.02",
                                    facecolor=face, edgecolor=edge))
        label = G.nodes[node].get("label", str(node))
        label = label.replace("Alternate ", "")
        text = "\n".join(textwrap.wrap(label, 12))
        machines = G.nodes[node].get("machines")
        if machines:
            text += "\nx" + str(machines)
        ax.text(x, y, text, ha="center", va="center", fontsize=6)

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
    if show:
        plt.show()
    plt.close(fig)

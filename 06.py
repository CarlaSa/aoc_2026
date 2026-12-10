import re

from download_inputs import load_inputs
from collections import defaultdict

input = load_inputs(6)

# input = """
# 7-8
# 6-9,8
# 1-4,6
# 5-7,6,2
# 9-2,4
# 3-1
# 8-3
# """

def parse_input(input):
    connenctions = defaultdict(set)
    ids = set()
    for line in input.strip().split("\n"):
        start, rest = line.split("-")
        rest = rest.split(",")
        connenctions[start].update(set(rest))
        for r in rest:
            ids.add(r)
            connenctions[r].add(start)
        ids.add(start)
    return connenctions

connections = parse_input(input)
ids = list(connections.keys())
# n_neighbors = {id : len(connections[id]) for id in ids}

edges = set(id for id in ids if len(connections[id]) < 4)
not_edges = set(id for id in ids if id not in edges)
for i in range(1000):
    new_edges = set()
    if len(not_edges) < 2:
        break
    for id in not_edges:
        neighbors = connections[id]
        if any(n in edges for n in neighbors):
            new_edges.add(id)
    edges.update(new_edges)
    not_edges = set(id for id in ids if id not in edges)

print(f"The light in the center is {not_edges.pop()}")

coordinates = dict()

coordinates["1"] = {tuple((47,30))}
coordinates["2"] = {tuple((29,59))}
coordinates["3"] = {tuple((56,35))}
# coordinates["1"] = {tuple((11,20))}
# coordinates["2"] = {tuple((10,22))}
# coordinates["3"] = {tuple((12,20))}

goal = "2026"


# coordinates_lookup = {coord: id for id, coord in coordinates.items()}

def get_candidates(coord):
    x,y = coord
    return {(x, y + 1), (x, y - 1), (x + 1, y), (x - 1, y)}

def get_all_candidates(candidates_neighbor):
    # if len()
    # if isinstance(candidates_neighbor, tuple):
    #     return get_candidates(candidates_neighbor)
    # else:
    all_candidates = [c for c_n in candidates_neighbor for c in get_candidates(c_n)]
    all_candidates = set(all_candidates)
    return all_candidates

queue = list(coordinates.keys())

looked_at = set()

while queue:
    id = queue.pop(0)
    coords_id = coordinates[id] # set of tuples
    candidate_coords_neigh = get_all_candidates(coords_id)

    if len(coords_id) == 1:
        looked_at.add(id)

    for neighbor in connections[id]:
        change_happened = False
        if neighbor not in coordinates:
            coordinates[neighbor] = candidate_coords_neigh
            change_happened = True
        else:
            new_coords = candidate_coords_neigh & coordinates[neighbor]
            if new_coords != coordinates[neighbor]:
                change_happened = True
                coordinates[neighbor] = new_coords

        if neighbor not in looked_at and change_happened:
            queue.append(neighbor)


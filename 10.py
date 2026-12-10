from math import inf
from itertools import permutations
import time
from download_inputs import load_inputs
from helpers import simcmap

test_input = """
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""

def do_dijkstra(vertices, edges):
    pass


objects = {
    "#": -1, # obstacle
    "S": 2, # goal
    "@": 1, # start
    ".": 0 # empty
}
get_symb = {v:k for k, v in objects.items()}

def draw(arr, return_string = False):
    out =  "\n".join(
        [
            "".join(get_symb[v] for v in line)
            for line in arr
        ]
    )
    if return_string:
        return out
    else:
        print(out)



class Map:
    def __init__(self, array, n_rows, n_cols, debug_time = True):
        self.array = array
        self.n_rows = n_rows
        self.n_cols = n_cols
        self.n_data = n_cols * n_rows

        self.vertices = None
        self.edges = None
        self.distances = None
        self.robot_positions = None
        self.end_positions = None
        self.components = None
        self.components_lookup = None

        self.locat_robots_and_end()
        self.all_walkable_tiles()
        self.create_edges()
        self.create_components_list()

        self.debug_time = debug_time

    @classmethod
    def from_str(self, s):
        lines = s.split("\n")
        arr = []
        for line in lines:
            arr.append(list(map(lambda x: objects[x], line)))

        lens = [len(line) for line in arr]
        assert min(lens) == max(lens)
        n_cols = max(lens)
        n_rows = len(lens)

        # flatten
        arr = [x for a in arr for x in a]

        return Map(arr, n_rows, n_cols)

    def locat_robots_and_end(self):
        robots = []
        ends = []
        for k in range(self.n_data):
            if self[k] == 1:
                robots.append(k)
            elif self[k] == 2:
                ends.append(k)
        self.robot_positions = robots
        self.end_positions = ends


    def all_walkable_tiles(self):
        walkable_tiles = []
        for i in range(self.n_rows * self.n_cols):
            if self[i] != -1:
                walkable_tiles.append(i)
        self.vertices = walkable_tiles


    def create_edges(self):
        edges = []
        for k in self.vertices:
            neighbors = self.get_neighbors(k)
            for n in neighbors:
                edge = (k, n)
                edge = tuple(sorted(edge))
                edges.append(edge)
        # undirected
        edges = set(edges)
        self.edges = edges

    def __getitem__(self, key):
        if type(key) == int:
            return self.array[key]
        else:
            key = self.tuple_to_flat(key[0], key[1])
            return self.array[key]

    def flat_to_tuple(self, k):
        return divmod(k, self.n_cols)

    def tuple_to_flat(self, i, j):
        return i * self.n_cols + j

    def create_components_list(self):
        components = []
        visited = {v: False for v in self.vertices}
        for vertice in self.vertices:
            if not visited[vertice]:
                current = []
                queue = [vertice]
                while queue:
                    v = queue.pop(0)
                    current.append(v)
                    visited[v]= True
                    for n in self.get_neighbors(v):
                        if not visited[n]:
                            queue.append(n)
                components.append(current)
        lookup = dict()
        for i, comp in enumerate(components):
            for v in comp:
                lookup[v] = i
        self.components = components
        self.components_lookup = lookup


    def get_neighbors(self, k_or_i, j = None):
        if j is None:
            i, j = self.flat_to_tuple(k_or_i)
        else:
            i = k_or_i
        possible_neighbors = [
            [i +1, j], [i -1, j], [i, j + 1], [i, j - 1]
        ]
        return [self.tuple_to_flat(k[0], k[1]) for k in possible_neighbors if self[k] >= 0]

    def bfs(self):
        min_distance_per_robot = []
        for robot in self.robot_positions:
            vertices = self.components[self.components_lookup[robot]]
            end_positions_findable = [e for e in self.end_positions if e in vertices]
            visited = {v: False for v in vertices}
            distance =dict()

            queue = [robot]
            distance[robot] = 0
            visited[robot] = True

            while queue:
                v = queue.pop(0)
                d = distance[v]
                for n in self.get_neighbors(v):
                    if not visited[n]:
                        visited[n] = True
                        distance[n] = d + 1
                        queue.append(n)

                if all(visited[s] for s in end_positions_findable):
                    break
            min_distance_per_robot.append([distance[v] if v in end_positions_findable else inf for v in self.end_positions])
        return min_distance_per_robot

    def task1(self):
        start = time.time()

        relevant_distances = self.bfs()

        start = time.time()
        best_mapping = None
        min_dist = inf

        possible_i = [
            [j for (j,d) in enumerate(distances_to_robot) if d < inf] for distances_to_robot in relevant_distances
        ]

        def create_all_possible_permutations(possible_indices, forbidden_indices = tuple()):
            possible_0 = possible_indices[0]
            rest = possible_indices[1:]
            if len(rest) == 0:
                return [p for p in possible_indices if p not in forbidden_indices]
            possibilities = []
            for i in possible_0:
                if i not in forbidden_indices:
                    recursive_pos = create_all_possible_permutations(rest, forbidden_indices + (i,))
                    possibilities += [[i] + pos for pos in recursive_pos]
            return possibilities


        for i_ordering in create_all_possible_permutations(possible_i):
            dist = sum(relevant_distances[i][i_ordering[i]] for i in range(len(self.end_positions)))
            if dist < min_dist:
                min_dist = dist
                best_mapping = i_ordering

        if self.debug_time:
            print("calculated best pairs, took" + str(time.time() - start))
        return min_dist



    def __repr__(self):
        out = ""
        for i in range(self.n_rows):
            for j in range(self.n_cols):
                symb =  get_symb[self[i,j]]
                k = self.tuple_to_flat(i,j)
                if k in self.components_lookup:
                    component = self.components_lookup[k]
                    out += simcmap(symb, component)
                else:
                    out += symb
            out += "\n"
        return out


def parse(inp):
    maps = [Map.from_str(one_map_input) for one_map_input in inp.strip().split("\n\n")]
    return maps



if __name__ == "__main__":
    inp = test_input
    inp = load_inputs(10)
    karten = parse(inp=inp)
    min_dist = 1
    for i, karte in enumerate(karten):
        print(f"Karte {i} / {len(karten)}")
        d = karte.task1()
        min_dist *= d
    print("Task 1: ", min_dist)


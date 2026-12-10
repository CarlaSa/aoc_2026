from collections import defaultdict, deque

from download_inputs import load_inputs

test_input = """
...#..
......
F...F.
L..7..
......
...#..
"""

larger_test_input = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""


pretty_map = {
    "-": "───",
    "F": " ┌─",
    "L": " └─",
    "J": "─┘ ",
    "7": "─┐ ",
    "|": " | ",
    "#": " ■ ",
    ".": " . "
}


# class Tile:
#     def __init__(self, x, y):
#         self.x = x
#         self.y = y
#
#     def up(self):
#         return Tile(self.x-1, self.y)
#     def down(self):
#         return Tile(self.x+1, self.y)
#     def right(self):
#         return Tile(self.x, self.y+1)
#     def left(self):
#         return Tile(self.x, self.y-1)



allowed_directions = {
    "L": ("up", "right"),
    "F": ("down", "right"),
    "|": ("up", "down"),
    "J": ("up", "left"),
    "7": ("down", "left"),
    "#": (),
    "-": ("left", "right"),
}

reverse_directions = {
    "down": "up",
    "up": "down",
    "right": "left",
    "left": "right",
}

class Maze:
    def __init__(self, n, m, maze, num_obstacles, connections = None,
                 neighbors = None, components = None, components_lookup = None,
                 ):
        self.n = n
        self.m = m
        self.maze = maze
        self.num_obstacles = num_obstacles

        if neighbors is None or self.connections == None:
            self.create_connection_dicts()
        else:
            self.neighbors = neighbors
            self.connections = connections
        if components_lookup is None or components is None:
            self.get_all_zusammenhang()

    def num_unknown(self):
        u = 0
        for i in range(self.n):
            for j in range(self.m):
                if self.is_unknown(i, j):
                    u += 1
        return u

    def create_connection_dicts(self):
        connections = dict()
        neighbors = dict()

        for i in range(self.n):
            for j in range(self.m):
                c = dict()
                n = dict()
                for direction, coord in self.get_neighbors(i, j).items():
                    status = self.get_connection_status(i, j, coord[0], coord[1], direction)
                    info_dict = {
                        "coord": coord,
                        "connected": status,
                    }
                    n[direction] = info_dict
                    if status:
                        c[direction] = info_dict
                connections[(i, j)] = c
                neighbors[(i, j)] = n

        self.neighbors = neighbors
        self.connections = connections


    @classmethod
    def from_input(cls, input):
        num_obstacles = input.count("#")
        input = input.strip().split("\n")
        n,m = len(input), len(input[0])
        maze= [[j for j in i] for i in input]
        return cls(n,m,maze, num_obstacles = num_obstacles)

    def get_all_zusammenhang(self):
        components = dict()
        components_lookup = dict()
        looked_at = set()
        current_comp = 0
        for i in range(self.n):
            for j in range(self.m):
                if (i,j) not in looked_at:
                    c = []
                    queue = [(i,j)]
                    while queue:
                        elem = queue.pop()
                        if elem in looked_at:
                            continue
                        c.append(elem)
                        looked_at.add(elem)
                        for n, v in self.connections[elem].items():
                            queue.append(v["coord"])

                    components_lookup[current_comp] = c
                    for cc in c:
                        components[cc] = current_comp
                    current_comp += 1
        self.components = components
        self.components_lookup = components_lookup
        # print(components_lookup)

    def __getitem__(self, coord):
        i, j = coord
        return self.maze[i][j]

    def is_unknown(self, i, j):
        return self.maze[i][j] == "."

    def is_not_outside(self, i, j):
        return 0 <= i < self.n and 0 <= j < self.m

    def get_neighbors(self, i, j):
        candidates = {
            "down": (i + 1, j),
            "up": (i - 1, j),
            "left": (i, j - 1),
            "right": (i, j + 1),
        }
        return {
            c: v for c, v in candidates.items()
            if self.is_not_outside(v[0], v[1])
        }

    def get_connection_status(self, i, j, ni, nj, direction):
        if not self.is_unknown(i, j):
            symb = self[i, j]
            return direction in allowed_directions[symb]
        elif not self.is_unknown(ni, nj):
            symb = self[ni, nj]
            reverse_direction = reverse_directions[direction]
            return reverse_direction in allowed_directions[symb]
        else:
            return None

    def set_connection_status(self, i, j, ni, nj, direction):
        status = self.get_connection_status(i, j, ni, nj, direction)
        old_status = self.neighbors[(i, j)][direction]["connected"]
        if status == old_status:
            return

        if old_status:
            raise Exception

        self.neighbors[i, j][direction]["connected"] = status
        self.neighbors[ni, nj][reverse_directions[direction]]["connected"] = status

        if status:
            self.connections[i, j][direction] = {
                "coord": (ni, nj),
                "connected": True,
            }
            self.connections[ni, nj][reverse_directions[direction]] ={
                "coord": (i,j),
                "connected": True,
            }
            comp1 = self.components[(i,j)]
            comp2 = self.components[(ni,nj)]

            new = min(comp1, comp2)
            other = max(comp1, comp2)
            if new == other:
                return

            together = self.components_lookup[comp1] + self.components_lookup[comp2]
            for c in together:
                self.components[c] = new
            self.components_lookup[new] = together
            del self.components_lookup[other]



    def __setitem__(self, coord, value):
        if coord == (2, 1):
            print("debug")
        x,y = coord
        if not self.is_unknown(x, y):
            raise ValueError("Overwriting forbidden")
        if value in [".", "#", "7", "L", "F", "J", "-", "|"]:
            self.maze[x][y] = value
            for direction, (nx, ny) in self.get_neighbors(x, y).items():
                self.set_connection_status(x, y, nx, ny, direction)
        else:
            raise ValueError("Invalid value")

    def __repr__(self):
        return "\n".join(
            "".join(pretty_map[m] for m in line)
            for line in self.maze
        )

    def print_ugly(self):
        print("\n".join("".join(m) for m in self.maze))


    def iter_unknowns(self):
        for i in range(self.n):
            for j in range(self.m):
                if self.is_unknown(i, j):
                    yield (i, j)

    @staticmethod
    def get_right_symbol(dirs):
        connection_mapping = {
            ("up", "down"):    "|",
            ("up", "right"):   "L",
            ("up", "left"):    "J",
            ("down", "right"): "F",
            ("down", "left"):  "7",
            ("left", "right"): "-",
        }
        if dirs in connection_mapping:
            return connection_mapping[dirs]
        else:
            return connection_mapping[dirs[::-1]]

    def identify_potential_loops(self):
        # go through current maze and change connection status where loops force these
        for coord in self.iter_unknowns():
            pass



    def set_easily_findables(self, task1 = True):
        i = 0
        for loop in range(10000):
            for coord in self.iter_unknowns():
                i +=1
                neighbors = self.neighbors[coord]
                connectable_neighbors = {
                    n: v for n, v in neighbors.items() if v["connected"] in [True, None]
                }
                connected_neighbors = {
                    n: v for n, v in connectable_neighbors.items() if v["connected"]
                }
                if len(connected_neighbors) == 2:
                    dirs = tuple(connected_neighbors.keys())
                    symb = self.get_right_symbol(dirs)
                    self[coord] = symb
                    i = 0
                elif len(connectable_neighbors) == 2:
                    dirs = tuple(connectable_neighbors.keys())
                    symb = self.get_right_symbol(dirs)
                    self[coord] = symb
                    i = 0
                # for c in [connected_neighbors, connectable_neighbors]:
                #     if len(c) == 2:
                #         dirs = tuple(c.keys())
                #         symb = self.get_right_symbol(dirs)
                #         self[coord] = symb
                #         i = 0
                #         break
                # try to set some connections based on components
                elif not task1:
                    if len(self.components_lookup) > self.num_obstacles + 2:
                        curr_comp = self.components[coord]
                        comp_neighbors = defaultdict(list)

                        for n in connectable_neighbors:
                            if n in connected_neighbors:
                                continue
                            n_coord = connectable_neighbors[n]["coord"]
                            if self.components[n_coord] == curr_comp:
                                self.neighbors[coord][n]["connected"] = False
                                self.neighbors[n_coord][reverse_directions[n]]["connected"] = False
                            else:
                                comp_neighbors[self.components[n_coord]].append(n)


                        if len(connected_neighbors) + len(comp_neighbors) == 2:
                            if len(connected_neighbors) == 1:
                                # only one
                                continue
                                # dirs = tuple(list(connected_neighbors.keys()) +
                                #              list(comp_neighbors.values())[0]
                                #              )
                                # symb = self.get_right_symbol(dirs)
                                # self[coord] = symb

                                # for comp, neighbors in comp_neighbors.items():
                                #     if len(neighbors) == 1:
                                #         dirs = tuple(list(connected_neighbors.keys()) +
                                #                      list(neighbors.keys()))
                                #         symb = self.get_right_symbol(dirs)
                                #         self[coord] = symb
                                        # n = neighbors[0]
                                        # n_coord = connectable_neighbors[n]["coord"]
                                        #
                                        #
                                        # self.neighbors[coord][n]["connected"] = True
                                        # self.neighbors[n_coord][reverse_directions[n]]["connected"] = True

                                # 1 amongst comp_neighbors
                                # key =


                    #     for comp, dirs in comp_neighbors.items():
                    #         if len(dirs) == 1:
                    #             direction = dirs[0]
                    #             i,j = coord
                    #             ni, nj = self.neighbors[i,j][dirs[0]]["coord"]
                    #
                    #
                    #             self.connections[i, j][direction] = {
                    #                 "coord":     (ni, nj),
                    #                 "connected": True,
                    #             }
                    #             self.connections[ni, nj][
                    #                 reverse_directions[direction]] = {
                    #                 "coord":     (i, j),
                    #                 "connected": True,
                    #             }





                i +=1
                if i >= self.n * self.m:
                    return


    def get_printing_cost(self):
        base_cost = {
            "|" : 2,
            "-" : 3,
            "F" : 5,
            "7" : 7,
            "L" : 11,
            "J" : 13,
        }
        cost = 0
        for i in range(self.n):
            for j in range(self.m):
                pos_cost = 1 + i + j * 1000
                if self[i, j] in base_cost:
                    cost += base_cost[self[i, j]] * pos_cost
        return cost

if __name__ == "__main__":

    inp = load_inputs(9)
    # inp = test_input # cost = 290521
    # inp = larger_test_input
    m = Maze.from_input(inp)
    m.set_easily_findables()
    # `print`(m)
    print(m.get_printing_cost())
    print(m.num_unknown())
    m.set_easily_findables(task1=False)
    # print(m)
    print(m.num_unknown())

    m.set_easily_findables(task1=False)
    print(m)




from collections import defaultdict

from download_inputs import load_inputs
import re
import numpy as np
from einops import rearrange

regex_coord =   re.compile(r"(?P<Object>[A-Z]+) is at (?P<Coord>\d+,\d+)")
regex_between = re.compile(r"(?P<Object>[A-Z]+) is between (?P<Other1>[A-Z]+) and (?P<Other2>[A-Z]+)")
regex_dist =    re.compile(r"(?P<Object>[A-Z]+) is (?P<Coord>[\+\-]{1}\d+,[\+\-]{1}\d+) from (?P<Other>[A-Z]+)")
regex_node =    re.compile(r"([A-Z]+)")

test_input = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

input = test_input


coord_instr = re.findall(regex_coord, test_input)
between_instr = re.findall(regex_between, test_input)
dist_instr = re.findall(regex_dist, test_input)

assert len(coord_instr) + len(between_instr) + len(dist_instr) == len(test_input.strip().split("\n"))


class Coord:
    def __init__(self, x, y):
        self.x = int(x)
        self.y = int(y)
    def __add__(self, other):
        return Coord(self.x + other.x, self.y + other.y)
    def __sub__(self, other):
        return Coord(self.x - other.x, self.y - other.y)
    def __mul__(self, other: float | int):
        return Coord(self.x * other, self.y * other)
    def __rmul__(self, other: float | int):
        return Coord(self.x * other, self.y * other)
    def middle(self, other):
        return Coord((self.x + other.x) / 2, (self.y + other.y) / 2)
    def __repr__(self):
        return f"({self.x}, {self.y})"
    def __str__(self):
        return f"({self.x}, {self.y})"

    @classmethod
    def from_string(self, string):
        x, y = string.split(",")
        return Coord(int(x), int(y))

def do_instruction(instruction, coords):
    if instruction["kind"] == "dist":
        target, other, dist = instruction["target"], instruction["other"], instruction[
            "dist"]
        if other in coords and target in coords:
            raise "Strange, this is not necessary"
        elif other in coords:
            coords[target] = coords[other] + dist
            return True
        elif target in coords:
            coords[other] = coords[target] - dist
            return True
        return False

    elif instruction["kind"] == "between":
        target, other1, other2 = instruction["target"], instruction["other1"], \
        instruction["other2"]
        if other1 in coords and other2 in coords and target in coords:
            raise "Strange, this is not necessary"
        if other1 in coords and other2 in coords:
            coords[target] = coords[other1].middle(coords[other2])
            return True
        elif target in coords:
            if other1 in coords:
                coords[other2] = 0.5 * (2 * coords[other1] - coords[target])
                return True
            elif other2 in coords:
                coords[other1] = 0.5 * (2 * coords[other2] - coords[target])
                return True
    else:
        raise "Bad instruction"

def parse(input):
    # input = test_input
    coords = {instr.group("Object"): Coord.from_string(instr.group("Coord")) for instr
              in regex_coord.finditer(input)}
    instructions = []
    for instr in regex_between.finditer(input):
        instructions.append(
            {
                "kind":   "between",
                "target": instr.group("Object"),
                "other1": instr.group("Other1"),
                "other2": instr.group("Other2"),
            }
        )

    for instr in regex_dist.finditer(input):
        instructions.append(
            {
                "kind":   "dist",
                "target": instr.group("Object"),
                "other":  instr.group("Other"),
                "dist":   Coord.from_string(instr.group("Coord")),
            }
        )
    return coords, instructions


def task1():
    input = load_inputs(7)
    coords, instructions = parse(input)

    n = len(instructions)

    while instructions and "SHOVEL" not in coords:
        instruction = instructions.pop(0)
        if not do_instruction(instruction, coords):
            instructions.append(instruction)

    print(coords["SHOVEL"])

    no_change = 0
    while instructions:
        instruction = instructions.pop(0)
        if not do_instruction(instruction, coords):
            instructions.append(instruction)
            no_change += 1
        if no_change >= n:
            break

    print(f"After exausting simple methods {len(instructions)}  of {n} instructions are still unfullfilled")


def task2():
    input = load_inputs(7)
    coords, instructions = parse(input)
    nodes = set(regex_node.findall(input))
    node_translator = dict(zip(nodes, list(range(len(nodes)))))
    n_instructions = len(input.strip().split("\n"))
    print(f"Number of instructions: {n_instructions}")
    print(f"Number of nodes: {len(nodes)}")
    A = []
    b = []
    for name, coord in coords.items():
        i = node_translator[name]
        empty = np.zeros((2 * len(nodes)))
        empty[2* i] = 1
        A.append(empty)
        empty = np.zeros((len(nodes)* 2))
        empty[2 * i + 1] = 1
        A.append(empty)
        b.append(np.array([coord.x]))
        b.append(np.array([coord.y]))


    for instruction in instructions:
        if instruction["kind"] == "dist":
            i = node_translator[instruction["target"]]
            j = node_translator[instruction["other"]]
            dist = instruction["dist"]
            empty = np.zeros((2*len(nodes)))
            empty[2*i] = 1
            empty[2*j] = -1
            A.append(empty)
            b.append(np.array([dist.x]))
            empty = np.zeros((len(nodes)* 2))
            empty[2 * i + 1] = 1
            empty[2*j + 1] = -1
            A.append(empty)
            b.append(np.array([dist.y]))

        elif instruction["kind"] == "between":
            i = node_translator[instruction["target"]]
            j = node_translator[instruction["other1"]]
            k = node_translator[instruction["other2"]]
            empty = np.zeros((len(nodes) * 2))
            empty[2*i] = 1
            empty[2 * j] = -0.5
            empty[2*k] = -0.5
            A.append(empty)
            b.append(np.array([0]))
            empty = np.zeros((len(nodes)* 2))
            empty[2 * i + 1] = 1
            empty[2 * j + 1] = -0.5
            empty[2 * k + 1] = -0.5
            A.append(empty)
            b.append(np.array([0]))

    A = np.stack(A, axis=0)
    b = np.stack(b, axis=0)
    U, S, Vh = np.linalg.svd(A, full_matrices=False)
    x = Vh.T @ np.diag(1 / S) @ U.T @ b
    i = node_translator["X"]
    print(x[2*i], x[2*i+1])



if "__main__" == __name__:
    task1()
    task2()
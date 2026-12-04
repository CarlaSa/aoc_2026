from itertools import combinations

from download_inputs import load_inputs
from helpers import time_wrapper

class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vector(self.x - other.x, self.y - other.y)

    def clockwise(self):
        return Vector(self.y, -self.x)

    def __repr__(self):
        return f"({self.x}, {self.y})"

    def __neg__(self):
        return Vector(-self.x, -self.y)

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

    def __hash__(self):
        return hash((self.x, self.y))


def parse(some_input):
    coords = []
    xs = []
    ys = []
    by_x = dict()


    for i in range(len(some_input)):
        js = []
        for j in range(len(some_input[i])):
            if some_input[i][j] == "#":
                coords.append((i, j))
                xs.append(i)
                ys.append(j)
                js.append(j)
        if len(js) > 0:
            by_x[i] = js

    return coords, xs, ys, by_x

@time_wrapper
def task1(by_x):
    num_squares = 0
    for x in by_x:
        for tuple in combinations(by_x[x],2):
            l = tuple[1] - tuple[0]
            other_x = x + l
            if other_x in by_x:
                if tuple[0] in by_x[other_x] and tuple[1] in by_x[other_x]:
                    num_squares += 1
    return num_squares

@time_wrapper
def task2(coords):
    coords = set(Vector(x,y) for x,y in coords)
    num_squares = 0
    while len(coords) >= 4:
        x = coords.pop()
        for y in coords:
            l1 = x - y
            for l2 in [l1.clockwise()]:
                if y + l2 in coords and x+ l2 in coords:
                    num_squares += 1
    return num_squares

if __name__ == "__main__":
    my_input = load_inputs(3).split("\n")
    coords, xs, ys, by_x = parse(my_input)

    print(task1(by_x))
    print(task2(coords))
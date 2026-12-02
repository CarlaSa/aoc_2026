from functools import reduce
from download_inputs import load_inputs
from collections import defaultdict

order = dict(zip("roygbv", range(6)))
program = load_inputs(2).strip()

def get_dist(start, end):
    return (order[end] - order[start] -1 ) % 6 + 1

start = "r"
total_dist = 0
for next_order in program:
    total_dist  += get_dist(start, next_order)
    start = next_order

print(total_dist)

colors_used = set(program)
l = len(program)
rearranged_dist = (l - len(colors_used) + 1) * 6
s = "r"
colors_used.remove(s)
while colors_used:
    distances = {c : get_dist(s, c) for c in colors_used}
    next = max(distances, key=lambda x: distances[x])
    rearranged_dist += distances[next]
    colors_used.remove(next)
    s = next

print(rearranged_dist)



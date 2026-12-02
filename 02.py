from download_inputs import load_inputs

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

# old version
colors_used = set(program)
l = len(program)
rearranged_dist = (l - len(colors_used) + 1) * 6
new_order = ("oygbv"[::-1])
curr = 5
for o in new_order:
    if o in colors_used:
        rearranged_dist += curr
        curr = 5
    else:
        curr -= 1
print(rearranged_dist)


# new version
dist = [5 if c in program else -1 for c in 'vbgyo']
dist = dist[:dist[::-1].index(5) + 1]
rearranged_dist = (len(program) - len(set(program)) + 1) * 6 + sum(dist)
print(rearranged_dist)
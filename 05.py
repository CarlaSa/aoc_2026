from download_inputs import load_inputs
from itertools import product
from math import log10, ceil
import re
# button_pattern = re.compile(r"(\[(.*)\])")


input = load_inputs(5)

# buttons = re.findall(button_pattern, input)
input = "[9] [*9] [/2] [1->9] [oct] [bksp]"

input =  [i.replace("[", "").replace("]", "") for i in input.strip().split("] [")]



def do_operation(op, current):
    if op == "bksp":
        if len(str(current)) == 1:
            return 0
        return int(str(current)[:-1])
    if "->" in op:
        a, b = op.split("->")
        return int(str(current).replace(a,b))
    if "*" in op:
        a = op[1:]
        return current * int(a)
    if "/" in op:
        a = op[1:]
        return current // int(a)
    if op == "oct":
        return int(str(oct(current))[2:])
    else:
        if current == 0:
            return int(op)
        else:
            return int(str(current) + str(op))


current = 0

# comb = list(product(input, repeat = 3)) + list(product(input, repeat = 2)) + list(product(input, repeat = 1))
comb = list(product(input, repeat = 3))

values = dict()
for c in comb:
    a = 0
    for op in c:
        a = do_operation(op, a)
    values[c] = a

l = values.values()
l = set(l)
print(sum(list(l)))


reachable_value = [0]
queue = [0]

while len(queue) != 0:
    current = queue.pop(0)
    for op in input:
        res = do_operation(op, current)
        if len(str(res)) >= 5:
            continue

        if res not in reachable_value:
            reachable_value.append(res)
            queue.append(res)


print(sum(reachable_value))



from functools import reduce
from download_inputs import load_inputs
from collections import defaultdict


ids = [int(id) for id in load_inputs(1).split("\n") if id]
id_freq = {id : ids.count(id) for id in set(ids)}

sorted_ids = sorted(id_freq.keys(), key = lambda x: id_freq[x], reverse = True)
top_3 = sorted_ids[:3]

print(reduce(lambda x, y: x * y, top_3))

bottom_3 = sorted_ids[-3:]
print(reduce(lambda x, y: x * y, bottom_3))
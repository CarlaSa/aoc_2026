from download_inputs import load_inputs
from helpers import time_wrapper
import re
from math import ceil

def parse(input):
    input = input.strip().splitlines()
    seed = input[0].split(":")[1].strip()
    start = int(input[1].split(":")[1])
    lenght = int(input[2].split(":")[1])
    return seed, start, lenght

# @time_wrapper
def get_password_v1(seed, start, length, assert_value = None):
    current = seed
    for i in range(10000000000):
        next = current[i -1 : i + i -1 ][::-1]
        current += next
        if len(current)>  start + lenght + 1:
            break
    password = current[start - 1 : start + lenght-1]
    if assert_value:
        assert password == assert_value
    else:
        return password

def get_password_v2(seed, start, lenght, assert_value = None):
    l = len(seed)
    f = lambda d: (2 *d + 1/4) **(1/2) - 1/2
    g = lambda n: (n +1) * n * 0.5

    def get_letter_at_idx(idx):
        if idx < 1:
            raise "bad"
        if idx <= l:
            return seed[int(idx -1)]
        n = ceil(f(idx - l))
        max_idx_curr_step = g(n) + l
        idx_rel = max_idx_curr_step - idx
        last_index = n + idx_rel
        return get_letter_at_idx(last_index)

    password = "".join([get_letter_at_idx(i) for i in range(start, start + lenght)])
    return password



if __name__ == "__main__":
    input = load_inputs(8)
    test_input = """
        Seed: abcde
        Password start: 60
        Password length: 8
    """

    seed, start, lenght = parse(test_input)
    password = get_password_v2(seed, start, lenght, assert_value="dceacbed")

    seed, start, lenght = parse(input)
    password = get_password_v2(seed, start, lenght)
    print("Task 1:")
    print(password)

    seed, start, lenght = parse(test_input)
    start = start + 100000000000000
    password = get_password_v2(seed, start, lenght, assert_value="edebcaac")


    seed, start, lenght = parse(input)
    start = start + 100000000000000
    password = get_password_v2(seed, start, lenght)
    print("Task 2:", password)
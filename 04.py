from functools import reduce

from download_inputs import load_inputs
from helpers import time_wrapper
from tasker import Tasker

def no_conflict(a, b):
    return True if a == "?" or b == "?" else a == b

def valid_letter(a, b):
    if not a or not b:
        return False
    if a in "roygbv":
        return a if no_conflict(a, b) else False
    return b


def get_minimal(padded, len_instr):
    snippets = [padded[j: j + len_instr] for j in range(0, len(padded), len_instr)]
    minimal = ""
    for k in range(len_instr):
        if letter:= reduce(valid_letter, (snip[k] for snip in snippets)):
            minimal += letter
        else:
            return False
    return minimal

def minimal_barcode(code):
    for len_instr in range(1, len(code) + 1):
        padded = code + "?"*((len_instr - len(code)) % len_instr)
        if minimal := get_minimal(padded, len_instr):
            return (minimal * (len(code)// len_instr +1))[:len(code)], minimal, len_instr

@time_wrapper
def task1(inputs):
    total_instructions = 0
    for input in inputs:
        code, minimal, i = minimal_barcode(input)
        total_instructions += i
    return total_instructions

@time_wrapper
def task2(inputs):
    inputs = "".join(inputs)
    code, minimal, i = minimal_barcode(inputs)
    return i

if __name__ == "__main__":
    inputs = load_inputs(4)
    inputs = [inp.strip() for inp in inputs.strip().split("\n")]
    print(task1(inputs))
    print(task2(inputs))

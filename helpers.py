from pprint import PrettyPrinter
from time import perf_counter_ns
import time

def time_wrapper(func):
    result_printer = PrettyPrinter(indent= 8)

    def wrapper(*args, **kwargs):
        start = perf_counter_ns()
        result = func(*args, **kwargs)
        end = perf_counter_ns()
        time_elapsed = end - start
        time_elapsed = time_elapsed / 1e9
        result_string = f"{func.__name__:10} --  {time_elapsed: .8f} seconds  -- result: "
        result_string += result_printer.pformat(result)
        return result_string
    return wrapper
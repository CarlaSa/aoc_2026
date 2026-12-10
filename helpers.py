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


color_codes = {
    "red": '\033[91m',
    "green": '\033[92m',
    "blue": '\033[94m',
    "yellow": '\033[93m',
    "cyan": '\033[96m',
    "magenta": '\033[95m',
    "purple": '\033[96m',
    "black": '\033[30m',
    "white": '\033[37m',
}


def rgb_color_code(r,g,b):
    return f"\033[38;2;{r};{g};{b}m"

def simcmap(string, color):
    if not isinstance(string, str):
        if isinstance(string, bool) or isinstance(string, np.bool_):
            string = f"{str(string):6}"
        elif isinstance(string, int) or isinstance(string, float):
            string = f"{string:3}"
        else:
            try:
                string = f"{string:3}"
            except:
                print(type(string))
                raise NotImplementedError
    if color is not None:
        if color in color_codes:
            CSTART = color_codes[color]
        elif isinstance(color, int):
            color = list(color_codes.keys())[color % len(color_codes)]
            CSTART = color_codes[color]
        elif len(color) == 3: # rgb
            CSTART = rgb_color_code(*color)
        CEND = '\033[0m'
        repr = CSTART + string + CEND


    else:
        repr = string

    return repr
import requests
from pathlib import Path
import datetime

cookie_path = Path("~/.config/aoc/session").expanduser()

def download_file(url, dest):
    cookie_path = Path("~/.config/aoc/session").expanduser()
    cookie = open(cookie_path, "r").read().strip()
    r = requests.get(url, cookies={"session": cookie})
    with open(dest, "w") as f:
        f.write(r.text)

def load_inputs(day):
    file_path = f"inputs/input_{day}.txt"
    if not Path(file_path).exists():
        url = f"https://adventofcode.com/2026/day/{day}/input"
        download_file(url, file_path)
    with open(file_path, "r") as f:
        return f.read()

if __name__ == "__main__":
    Path("inputs").mkdir(exist_ok=True)

    date_range = [datetime.date(2026, 12, i) for i in range(1, 12)]
    date_range = [date.day for date in date_range if date <= datetime.date.today()]

    for day in date_range:
        load_inputs(day)

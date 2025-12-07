import sys
from pathlib import Path
import random

from constants import BIOME_SIZE

sys.path.append(str((Path(__file__).resolve().parent.parent.parent / 'src').resolve()))


def get_coords(biome_size=BIOME_SIZE):
    half = biome_size / 2
    padded_half = half - 1

    edge = random.choice(["top", "bottom", "left", "right"])

    if edge == "top":
        x = random.uniform(-padded_half, padded_half)
        y = padded_half
    elif edge == "bottom":
        x = random.uniform(-padded_half, padded_half)
        y = -padded_half
    elif edge == "left":
        x = -padded_half
        y = random.uniform(-padded_half, padded_half)
    else:  # right
        x = padded_half
        y = random.uniform(-padded_half, padded_half)

    return (x, y)
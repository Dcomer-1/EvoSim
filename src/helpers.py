import sys
from pathlib import Path
import random
import bpy

from constants import BIOME_SIZE

sys.path.append(str((Path(__file__).resolve().parent.parent.parent.parent / 'src').resolve()))

def create_agent(x, y):
    """
    Create the visual Blender object for this agent at (x, y).
    @param x (float) x-coordinate to place the agent
    @param y (float) y-coordinate to place the agent
    @return (bpy.types.Object) created Blender object for the agent
    """
    bpy.ops.mesh.primitive_uv_sphere_add(location=(x, y, 0))
    obj = bpy.context.object
    obj.scale = (0.3, 0.3, 0.3)

    return obj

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
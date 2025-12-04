import random
import sys
import math
import bpy
from pathlib import Path
# sys.path.append('/Users/davey/Downloads/Evolution-Simulation-main/src')

sys.path.append(str((Path(__file__).resolve().parent.parent.parent / 'src').resolve()))
from agent import Agent 
from constants import BIOME_SIZE, NUM_AGENTS, X_BOUNDS, Y_BOUNDS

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

def spawn_agents(num_agents=NUM_AGENTS, biome_size=BIOME_SIZE):
    """
    Spawn a list of Agent instances positioned along the biome edges.
    @param num_agents (int) number of agents to spawn (default uses constant)
    @param biome_size (float) size of the square biome area
    @return list[Agent] list of created Agent objects
    """
    agents = []

    for i in range(num_agents):
        x, y = get_coords()

        agent = Agent(i, x, y)
        agents.append(agent)

    return agents


def spawn_food(num_food=20, biome_size=BIOME_SIZE):
    """
    Create visual food objects randomly placed within the biome bounds.
    @param num_food (int) number of food items to spawn
    @param biome_size (float) unused here but kept for API consistency
    @return list[bpy.types.Object] list of Blender objects representing food
    """
    food = []
    for i in range(num_food):
        x = random.uniform(X_BOUNDS[0], X_BOUNDS[1])
        y = random.uniform(Y_BOUNDS[0], Y_BOUNDS[1])
        
        #Food Sphere
        bpy.ops.mesh.primitive_uv_sphere_add(location=(x, y, 0))
        obj = bpy.context.active_object
        obj.scale = (0.15, 0.15, 0.15)
        obj.name = f"Food_{i}"

        mat = bpy.data.materials.new(name=f"FoodMat_{i}")
        mat.diffuse_color = (1.0, 0.3, 0.2, 1)
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)

        food.append(obj)

    return food
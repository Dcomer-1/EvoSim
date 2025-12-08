from constants import STEP_SIZE, X_BOUNDS, Y_BOUNDS, WANDER_TYPE, ENERGY_SCALING
import sys
import random
import numpy as np
from pathlib import Path

from astar import find_path_a_star

sys.path.append(str((Path(__file__).resolve().parent.parent.parent.parent / 'src').resolve()))

def move_towards_food(agent):
    nf = agent.find_nearest_food()
    if nf is not None:
        if not agent.current_path:
            start = agent.obj.location
            end = nf.location
            grid_map = {}
            agent.current_path = find_path_a_star(start, end, grid_map)
        reached = agent.move_towards(nf, STEP_SIZE)

        if reached:
            eaten = agent.try_eat(nf)

def move_to_random_point(agent):
    dx = random.uniform(-STEP_SIZE, STEP_SIZE)
    dy = random.uniform(-STEP_SIZE, STEP_SIZE)

    if (agent.obj.location.x + dx < X_BOUNDS[0]) or (agent.obj.location.x + dx > X_BOUNDS[1]):
        dx *= -1
    if (agent.obj.location.y + dy < Y_BOUNDS[0]) or (agent.obj.location.y + dy > Y_BOUNDS[1]):
        dy *= -1

    # create simple object-like with location attributes for move_towards
    agent.obj.location.x += dx
    agent.obj.location.y += dy

    move_factor = 5
    agent.energy = max(0.0, agent.energy - ((agent.size ** 0.75) * (
        agent.speed ** 3) * move_factor) * ENERGY_SCALING)

def wander(agent):
    dx, dy = agent.get_movement()

    new_x = agent.obj.location.x + dx
    new_y = agent.obj.location.y + dy

    if new_x < X_BOUNDS[0] or new_x > X_BOUNDS[1]:
        filtered_list = [wander_t for wander_t in WANDER_TYPE if wander_t != agent.wander_type]
        agent.wander_type = np.random.choice(filtered_list)
        dx *= -1
    if new_y < Y_BOUNDS[0] or new_y > Y_BOUNDS[1]:
        filtered_list = [wander_t for wander_t in WANDER_TYPE if wander_t != agent.wander_type]
        agent.wander_type = np.random.choice(filtered_list)
        dy *= -1

    agent.obj.location.x += dx
    agent.obj.location.y += dy

    move_factor = 5

    agent.energy = max(0.0, agent.energy - ((agent.size ** 0.75) * (
            agent.speed ** 3) * move_factor) * ENERGY_SCALING)

def stay(agent):
    agent.energy -= 0.01

def reproduce(agent):
    agent.attempt_reproduction()

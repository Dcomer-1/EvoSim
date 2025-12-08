import sys
import random
import numpy as np

from pathlib import Path
from agent import Agent
from constants import MUTATION_RATE, MIN_SPEED, MAX_SPEED, MIN_SIZE, MAX_SIZE

sys.path.append(str((Path(__file__).resolve().parent.parent.parent / 'src').resolve()))

from spawn import get_coords

def run_generation(agents, food):
    while any(agent.energy > 0 for agent in agents):
        for agent in agents:
            if agent.energy > 0:
                agent.random_movement()
        frame += 1
    return agents

def select_parents(agents, num_parents):
    agentsFitnesses = [max(0.0, a.food_eaten + a.energy) for a in agents]
    totalFitness = sum(agentsFitnesses)
    probs = [ f / totalFitness for f in agentsFitnesses]
    selected_indices = np.random.choice(len(agents), 
                                      size=num_parents, 
                                      replace=False,
                                      p=probs)
    return [agents[i] for i in selected_indices]

def mutate_trait(value, mutation_rate=0.05, min_val=0.1, max_val=2.0):
    factor = 1 + random.uniform(-mutation_rate, mutation_rate)
    return min(max(value * factor, min_val), max_val)

def spawn_next_generation(controller, parents, num_agents):
    new_agents = []
    for i in range(num_agents):
        parent = random.choice(parents)
        speed = mutate_trait(parent.speed, MUTATION_RATE,
                              MIN_SPEED, MAX_SPEED)
        size = mutate_trait(parent.size, MUTATION_RATE,
                             MIN_SIZE, MAX_SIZE)

        x, y = get_coords()
        agent = Agent(i, x, y, controller)

        # trait inheritance
        agent.speed = speed
        agent.size = size
        agent.obj.scale = (size, size, size)
        agent.set_reproduction_status()

        # --- BRAIN INHERITANCE ---
        agent.brain = parent.brain.clone()
        # Optional: mutate NN weights slightly
        agent.brain.mutate_weights(rate=0.1, strength=0.1)

        try:
            agent.update_color()
        except Exception:
            pass
        new_agents.append(agent)
    return new_agents

def print_top_agents(agents, top_n=10):
    agents = sorted(agents, key=lambda a: (a.food_eaten, a.energy), reverse=True)
    print(f"Top {top_n} Agents' Traits:")
    for i in range(min(top_n, len(agents))):
        agent = agents[i]
        print(f"Agent {agent.num}: Food Eaten = {agent.food_eaten}, Energy = {agent.energy}, Speed = {agent.speed:.2f}, Size = {agent.size:.2f}")
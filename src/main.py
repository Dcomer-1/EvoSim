import sys
import bpy
import os
import random
import math
from mathutils import Vector
from pathlib import Path
from collections import deque
import heapq
from datetime import datetime
import csv

sys.path.append(str((Path(__file__).resolve().parent.parent / 'src').resolve()))

# Path for logs: folder next to the current .blend file
PROJECT_ROOT = Path(bpy.path.abspath("//"))
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# One CSV file per run
RUN_TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
LOG_PATH = LOG_DIR / f"agents_run_{RUN_TIMESTAMP}.csv"


# import importlib
# import plane, spawn, agent

# importlib.reload(plane)
# importlib.reload(spawn)
# importlib.reload(agent)

from plane import create_biome
from spawn import spawn_agents, spawn_food
from globals import food_global, agents_global, cycle_count, generation_count, cycle_frame_counter, pending_reset
from constants import FRAME_RATE, NUM_FOOD, GENERATION_LENGTH, CYCLE_FRAME_LIMIT, FRAME_DELAY, MATURITY_RATE,\
                        PARENTS_TO_KEEP, AGENTS_PER_GEN

from evolution import select_parents, spawn_next_generation, print_top_agents


def log_starting_agents(agents):
    """
    Create the CSV for this run and log the initial state (cycle 0).
    """
    with LOG_PATH.open("w", newline="") as f:
        writer = csv.writer(f)

        # Header row – keep this consistent with per-cycle logging
        writer.writerow([
            "cycle",
            "agent_id",
            "gender",
            "wander_type",
            "maturity",
            "energy",
            "alive",
            "food_eaten",
            "looking_to_mate",
            "spawn_x",
            "spawn_y",
            "vision_radius",
            "speed",
            "size",
            "obj_name",
            "obj_x",
            "obj_y",
            "obj_z",
        ])

        for a in agents:
            # basic attributes
            sx, sy = a.spawn_point
            speed = getattr(a, "speed", None)
            size = getattr(a, "size", None)

            # Blender object info (safe even if obj is None)
            obj = getattr(a, "obj", None)
            obj_name = obj.name if obj else None
            loc = obj.location if obj else None
            ox = loc.x if loc else None
            oy = loc.y if loc else None
            oz = loc.z if loc else None

            writer.writerow([
                cycle_count,      # at start this is 0
                a.num,
                a.gender,
                a.wander_type,
                a.maturity,
                a.energy,
                a.alive,
                a.food_eaten,
                a.looking_to_mate,
                sx,
                sy,
                a.vision_radius,
                speed,
                size,
                obj_name,
                ox,
                oy,
                oz,
            ])

    print(f"[LOG] Starting agents written to {LOG_PATH}")


def log_agents_for_cycle(agents):
    """
    Append one row per *alive* agent for the current cycle.
    Uses the module-level cycle_count.
    """
    with LOG_PATH.open("a", newline="") as f:
        writer = csv.writer(f)

        for a in agents:
            sx, sy = a.spawn_point
            speed = getattr(a, "speed", None)
            size = getattr(a, "size", None)

            obj = getattr(a, "obj", None)
            obj_name = obj.name if obj else None
            loc = obj.location if obj else None
            ox = loc.x if loc else None
            oy = loc.y if loc else None
            oz = loc.z if loc else None

            writer.writerow([
                cycle_count,
                a.num,
                a.gender,
                a.wander_type,
                a.maturity,
                a.energy,
                a.alive,
                a.food_eaten,
                a.looking_to_mate,
                sx,
                sy,
                a.vision_radius,
                speed,
                size,
                obj_name,
                ox,
                oy,
                oz,
            ])

    print(f"[LOG] Cycle {cycle_count} agents appended to {LOG_PATH}")

if __name__ == "__main__":
    biome = create_biome()
    agents = spawn_agents()
    food = spawn_food(NUM_FOOD)
    objName = "Sphere"

    # Populate the global variables
    food_global.clear()
    food_global.extend(food)

    agents_global.clear()
    agents_global.extend(agents)
    log_starting_agents(agents_global)

    def next_cycle():
        global agents_global, food_global
        global cycle_frame_counter, generation_count
        
        print(f"Cycle {cycle_count}, Agents {len(agents_global)}")

        if cycle_count % GENERATION_LENGTH == 0:
            generation_count += 1
            parents = select_parents(agents_global,len(agents_global))
            for obj in list(bpy.data.objects):
                if obj.name.startswith(f"{objName}"):
                    bpy.data.objects.remove(obj, do_unlink=True)
            agents_global.clear()
            
            new_agents = spawn_next_generation(parents, AGENTS_PER_GEN)
            agents_global.extend(new_agents)
            print(f"Starting generation {generation_count}")
        else: 
            for agent in agents_global: 
                agent.obj.location.x = agent.spawn_point[0]
                agent.obj.location.y = agent.spawn_point[1]

                agent.food_eaten = 0
                agent.maturity += MATURITY_RATE
                agent.set_reproduction_status()            

        # 2 — Respawn food for the new generation
        for food in food_global:
            bpy.data.objects.remove(food, do_unlink=True)

        food_global.clear()
        food_global.extend(spawn_food(NUM_FOOD))
           
        # 3 — Reset frame counter
        cycle_frame_counter = 0
    
        # Delete all graves
        for obj in list(bpy.data.objects):
            if obj.get("is_grave"):
                bpy.data.objects.remove(obj, do_unlink=True)


    def update_agents(scene):
        """
        Blender frame handler: move agents on configured frame intervals.
        @param scene (bpy.types.Scene) current Blender scene passed by handler
        @return None
        """
        global cycle_count, generation_count, cycle_frame_counter, pending_reset
        frame = scene.frame_current

        if len(agents_global) == 0:
            return
        
        if pending_reset:
            pending_reset = False
            bpy.context.scene.frame_set(0)
            return  # prevent movement logic on the reset frame
        
        # Only move every MOVE_INTERVAL frames
        if (frame % FRAME_RATE == 0) and (frame >= FRAME_DELAY):

            for agent in agents_global:
                agent.attempt_reproduction()
                agent.movement()

            cycle_frame_counter += FRAME_RATE
                
            if cycle_frame_counter >= CYCLE_FRAME_LIMIT:
                # End of current cycle – bump cycle counter
                cycle_count += 1

                # 🔹 Log all *alive* agents for this cycle
                log_agents_for_cycle(agents_global)

                # Move to the next cycle (reset positions, food, etc.)
                next_cycle()
                pending_reset = True  # schedule the frame reset
                return


    # Clear previous handlers to avoid duplicates
    bpy.app.handlers.frame_change_pre.clear()

    # Add your function to Blender's frame update system
    bpy.app.handlers.frame_change_pre.append(update_agents)

    print("Frame change handler added! Press Play to see movement.")
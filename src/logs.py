import bpy
import sys
from pathlib import Path
from datetime import datetime
import csv

sys.path.append(str((Path(__file__).resolve().parent.parent.parent.parent / 'src').resolve()))

# Path for logs: folder next to the current .blend file
PROJECT_ROOT = Path(bpy.path.abspath("//")).resolve().parent.parent
LOG_DIR = PROJECT_ROOT / "data/logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# One CSV file per run
RUN_TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
LOG_PATH = LOG_DIR / f"agents_run_{RUN_TIMESTAMP}.csv"
GENERATION_TRAITS_PATH = LOG_DIR / f"generation_traits_{RUN_TIMESTAMP}.csv"

def log_starting_agents(controller):
    """
    Create the CSV for this run and log the initial state (cycle 0).
    """
    with LOG_PATH.open("w", newline="") as f:
        writer = csv.writer(f)

        # Header row – keep this consistent with per-cycle logging
        writer.writerow([
            "cycle",
            "generation",
            "agent_id",
            "gender",
            "wander_type",
            "age",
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

        for a in controller.agents:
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
                controller.cycle_count,
                (controller.cycle_count-1)//5,
                a.num,
                a.gender,
                a.wander_type,
                a.age,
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
    
    # Initialize generation traits CSV
    with GENERATION_TRAITS_PATH.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "generation",
            "num_agents",
            "num_male",
            "num_female",
            "avg_age",
            "avg_energy",
            "total_alive",
            "avg_food_eaten",
            "total_looking_to_mate",
            "avg_vision_radius",
            "avg_speed",
            "avg_size",
        ])
    print(f"[LOG] Generation traits CSV initialized at {GENERATION_TRAITS_PATH}")


def log_agents_for_cycle(controller):
    """
    Append one row per *alive* agent for the current cycle.
    Uses the module-level cycle_count.
    """
    with LOG_PATH.open("a", newline="") as f:
        writer = csv.writer(f)

        for a in controller.agents:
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
                controller.cycle_count,
                (controller.cycle_count-1)//5,
                a.num,
                a.gender,
                a.wander_type,
                a.age,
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

    print(f"[LOG] Cycle {controller.cycle_count} agents appended to {LOG_PATH}")


def log_generation_traits(controller):
    """
    Calculate and log average traits for the current generation.
    Called at the end of each generation (every 5 cycles).
    """
    if len(controller.agents) == 0:
        return

    with GENERATION_TRAITS_PATH.open("a", newline="") as f:
        writer = csv.writer(f)
        
        # Calculate averages for all numeric traits
        num_agents = len(controller.agents)
        
        # Gender distribution
        num_male = sum(1 for a in controller.agents if a.gender == 'M')
        num_female = sum(1 for a in controller.agents if a.gender == 'F')
        
        # Numeric averages
        avg_age = sum(a.age for a in controller.agents) / num_agents
        avg_energy = sum(a.energy for a in controller.agents) / num_agents
        avg_food_eaten = sum(a.food_eaten for a in controller.agents) / num_agents
        avg_vision_radius = sum(a.vision_radius for a in controller.agents) / num_agents
        avg_speed = sum(a.speed for a in controller.agents) / num_agents
        avg_size = sum(a.size for a in controller.agents) / num_agents
        
        # Status counts
        total_alive = sum(1 for a in controller.agents if a.alive)
        total_looking_to_mate = sum(1 for a in controller.agents if a.looking_to_mate)

        writer.writerow([
            (controller.cycle_count - 1) // 5,
            num_agents,
            num_male,
            num_female,
            avg_age,
            avg_energy,
            total_alive,
            avg_food_eaten,
            total_looking_to_mate,
            avg_vision_radius,
            avg_speed,
            avg_size,
        ])

    print(f"[LOG] Generation {(controller.cycle_count - 1) // 5} traits logged to {GENERATION_TRAITS_PATH}")
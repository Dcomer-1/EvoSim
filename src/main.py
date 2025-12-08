import sys
import bpy
from pathlib import Path
from controller import SimulationController

sys.path.append(str((Path(__file__).resolve().parent.parent / 'src').resolve()))

if __name__ == "__main__":
    sim = SimulationController()
    sim.start_sim()

    # Clear previous handlers to avoid duplicates
    bpy.app.handlers.frame_change_pre.clear()

    # Add your function to Blender's frame update system
    bpy.app.handlers.frame_change_pre.append(sim.update_agents)

    print("Handler added. Press play!")
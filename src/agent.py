import sys
import bpy
import random
import math
import numpy as np
from pathlib import Path
from mathutils import Vector

# sys.path.append('/Users/davey/Downloads/Evolution-Simulation-main/src')
sys.path.append(str((Path(__file__).resolve().parent.parent.parent / 'src').resolve()))

from globals import food_global, agents_global
from astar import find_path_a_star
from helpers import get_coords
from constants import X_BOUNDS, Y_BOUNDS, STEP_SIZE, VISION_RADIUS,\
                      WANDER_TYPE, REPRODUCTION_PROBABILITY,\
                      MAX_SIZE, MAX_SPEED, MIN_SIZE, MIN_SPEED, MOVE_FACTOR, BASE_ENERGY,\
                      ENERGY_FACTOR, FOOD_ENERGY, ENERGY_SCALING, IDLE_BURN

class Agent:
    def __init__(self, num, x, y):
        """
        Initialize a new Agent and create its Blender object.
        @param num (int) unique identifier for the agent
        @param x (float) initial x position
        @param y (float) initial y position
        @param energy (int) initial energy amount
        @return None
        """
        self.num = num
        self.alive = True
        self.wander_type = np.random.choice(WANDER_TYPE)
        self.gender = np.random.choice(['M', 'F'])
        self.maturity = 0
        self.spawn_point = (x, y)
        self.food_eaten = 0
        self.looking_to_mate = False
        self.vision_radius = VISION_RADIUS
        self.obj = self.create_agent(x, y)
        self.size = random.uniform(MIN_SIZE, MAX_SIZE)
        self.speed = random.uniform(MIN_SPEED, MAX_SPEED) * (MAX_SIZE**MOVE_FACTOR / self.size)
        self.energy = BASE_ENERGY + ENERGY_FACTOR * max(0.0,((self.size - MIN_SIZE) - (self.speed - MIN_SPEED))) 
        self.current_path = []

        try:
            self.update_color()
            self.obj.scale = (self.size, self.size, self.size)
        except Exception:
            pass

    def normalize_value(self, value, min_val, max_val):
        return max(0.0, min(1.0, (
            value - min_val) / (max_val - min_val)))

    def update_color(self):

        #cumulative distribution function 
        speed_norm = self.normalize_value(self.speed,
                                          MIN_SPEED, MAX_SPEED)
        size_norm = self.normalize_value(self.size, 
                                          MIN_SIZE, MAX_SIZE)

        r = .1 + .9 * speed_norm
        b = .1 + .9 * size_norm
        #add green when sense trait is added
        color = (r, 0, b, 1)
        mat_name = f"AgentMat_{self.num}"
        mat = bpy.data.materials.get(mat_name)

        if mat is None:
            mat = bpy.data.materials.new(name=mat_name)
            try:
                mat.use_nodes = False
            except Exception:
                pass
        try:
            mat.diffuse_color = color
        except Exception:
            pass

        if self.obj.data.materials:
            self.obj.data.materials[0] = mat
        else:
            self.obj.data.materials.append(mat)    

    def create_agent(self, x, y):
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
    
    def print_agent(self):
        """
        Print a short summary of the agent's id and location to stdout.
        @return None
        """
        print(f"Agent - {self.num}")
        print(f"Gender - {self.gender}")
        print(f"Maturity - {self.maturity}")
        print(f"Looking to Mate - {self.looking_to_mate}")
        print("------------\n")
        loc = self.obj.location

    def find_visible_food(self, radius=VISION_RADIUS):
        """
        Find food objects within a circular radius around the agent.
        @param radius (float) search radius to look for food
        @return list of bpy objects: visible food sorted by distance
        """
        ax, ay, _ = self.obj.location
        radius_sq = radius * radius

        visible = []

        for food in food_global:
            
            fx, fy, _ = food.location

            # Check if inside circle
            dx = fx - ax
            dy = fy - ay
            dist_sq = dx*dx + dy*dy

            if dist_sq <= radius_sq:
                visible.append((food, math.sqrt(dist_sq)))

        visible.sort(key=lambda x: x[1])

        return [item[0] for item in visible]

    def find_nearest_food(self):
        """
        Return the nearest visible food object or None if none found.
        @return (bpy.types.Object|None) nearest food object or None
        """
        visible_food = self.find_visible_food()

        if len(visible_food) >= 1:
            return visible_food[0]
        
        return None

    def move_towards(self, target, step_size):

        """
        Move the agent towards a target object by up to `step_size`.
        @param target (bpy.types.Object) object to move towards
        @param step_size (float) maximum distance to move this step
        @return bool: True if target reached (or already at target), False otherwise
        """

        if target is None:
            return False

        dx = target.location.x - self.obj.location.x
        dy = target.location.y - self.obj.location.y
        dist = math.hypot(dx, dy)
        
        #1e-6 (like .000001) to avoid division by zero
        if dist < 1e-6:
            return True

        #David's modification
        step_size = (step_size +  self.speed) * .75

        step = min(step_size, dist)
        self.obj.location.x += (dx / dist) * step
        self.obj.location.y += (dy / dist) * step
        #David's modification
        move_factor = 5

        #self.energy -= step * 2
        self.energy = max(0.0, self.energy - ((self.size ** 0.75) * (
            self.speed ** 3) * move_factor) * ENERGY_SCALING)

        #1e-3 (like .001) to avoid floating point issues
        #Just in case the values are very close
        return dist <= step + 1e-3

    def try_eat(self, target, eat_distance=0.6):
        """
        Attempt to eat a nearby food object if within `eat_distance`.
        @param target (bpy.types.Object) food object to try to eat
        @param eat_distance (float) maximum distance to consume the food
        @return bool: True if eaten, False otherwise
        """
        if target is None:
            return False
        
        d = math.hypot(
            target.location.x - self.obj.location.x, 
            target.location.y - self.obj.location.y
        )

        if d <= eat_distance:
            try:
                bpy.data.objects.remove(target, do_unlink=True)
            except Exception:
                # best-effort removal; ignore if it fails in non-Blender environment
                pass

            #self.energy += 50
            self.food_eaten += 1
            self.energy = min(self.energy + (FOOD_ENERGY * (1.2 - .4 * self.size)), 100)

            # Remove it from the global food list
            if target in food_global:
                food_global.remove(target)

            return True

        return False
    
    def get_movement(self):
        """
        Compute a random (dx, dy) movement vector based on wander type.
        @param step (float) maximum magnitude for dx and dy
        @return tuple(float, float): dx and dy offsets
        """
        step = ((STEP_SIZE +  self.speed) * .75)

        if (self.wander_type == 'up_left'):
            dx = random.uniform(-step, 0)
            dy = random.uniform(0, step)
        elif (self.wander_type == 'up_right'):
            dx = random.uniform(0, step)
            dy = random.uniform(0, step)
        elif (self.wander_type == 'down_left'):
            dx = random.uniform(-step, 0)
            dy = random.uniform(-step, 0)
        else: # down_right
            dx = random.uniform(0, step)
            dy = random.uniform(-step, 0)

        return dx, dy
    
    def dead_agent(self):
        global agents_global
        print("Someone just died!!")
        grave_path = str((Path(__file__).resolve().parent.parent / 'blender' / 'Gravestone.blend').resolve())
        grave_name = "Grave"
        self.alive = False

        # --- LOAD THE GRAVE OBJECT ---
        with bpy.data.libraries.load(grave_path, link=False) as (data_from, data_to):
            if grave_name in data_from.objects:
                data_to.objects = [grave_name]
            else:
                raise ValueError(f"Object '{grave_name}' not found in {grave_path}")

        grave_obj = data_to.objects[0]
        grave_obj.scale = (0.15, 0.15, 0.15)

        # --- LINK THE OBJECT TO THE SCENE (IMPORTANT!) ---
        bpy.context.scene.collection.objects.link(grave_obj)

        # Tag it so we can delete it later
        grave_obj["is_grave"] = True

        # --- POSITION IT ---
        grave_obj.location = self.obj.location.copy()
        grave_obj.location.z = 0

        # --- CLEAN UP AGENT ---
        agents_global.remove(self)
        try:
            bpy.data.objects.remove(self.obj, do_unlink=True)
        except Exception:
            pass
    
    def movement(self):
        """
        Decide and execute the agent's movement for one simulation tick.
        This may move toward food or perform wandering behavior.
        @return None
        """
        if self.energy <= 0 and self.alive:
            self.dead_agent()
            return
        
        food = self.find_nearest_food()

        if food is not None:
            if not self.current_path:   #calculate new path if none exists
                start = self.obj.location
                end = food.location
                grid_map = {}
                self.current_path = find_path_a_star(start, end, grid_map)
           
            #David's Modification
            reached = self.move_towards(food, STEP_SIZE)

            if reached:
                self.try_eat(food)
            return

        
        # Wander until out of energy
        dx, dy = self.get_movement()

        new_x = self.obj.location.x + dx
        new_y = self.obj.location.y + dy

        if new_x < X_BOUNDS[0] or new_x > X_BOUNDS[1]:
            filtered_list = [wander_t for wander_t in WANDER_TYPE if wander_t != self.wander_type]
            self.wander_type = np.random.choice(filtered_list)
            dx *= -1
        if new_y < Y_BOUNDS[0] or new_y > Y_BOUNDS[1]:
            filtered_list = [wander_t for wander_t in WANDER_TYPE if wander_t != self.wander_type]
            self.wander_type = np.random.choice(filtered_list)
            dy *= -1

        dist = math.hypot(dx, dy)

        step_size = (STEP_SIZE +  self.speed) * .75
        step = min(step_size, dist) 
        self.obj.location.x += (dx / dist) * step
        self.obj.location.y += (dy / dist) * step
        
        move_factor = 5

        # Energy cost based on distance moved (David's modification)
        self.energy -= ((self.size ** 0.75) * (self.speed ** 3) * move_factor) * ENERGY_SCALING

    def find_potential_mates(self):
        mates = []
        ax, ay, _ = self.obj.location

        filtered_agents = [a for a in agents_global if a != self]
        # Constraint Satisfaction Problem
        for other in filtered_agents:
            if other is self:
                continue
            if other.gender == self.gender:
                continue
            if not other.looking_to_mate or not self.looking_to_mate:
                continue

            dx = other.obj.location.x - ax
            dy = other.obj.location.y - ay

            dist = math.hypot(dx, dy)

            if dist <= self.vision_radius:
                mates.append(other)
        return mates
    
    def set_reproduction_status(self):
        global agents_global

        if self.maturity < 1:
            self.looking_to_mate = False
            return
        
        self.looking_to_mate = random.random() < REPRODUCTION_PROBABILITY

        # self.set_color()

    # def set_color(self):
    #     if self.looking_to_mate:
    #         matr = bpy.data.materials.new("Red")
    #         matr.diffuse_color = (1,0,0,0.8)
    #         self.obj.active_material = matr
    #     else:
    #         matw = bpy.data.materials.new("White")
    #         matw.diffuse_color = (1,1,1,1)
    #         self.obj.active_material = matw

    def mutate_parent_traits(self, mate, mutation_rate=0.05, min_val=0.1, max_val=2.0):
        factor = 1 + random.uniform(-mutation_rate, mutation_rate)
        offSpringSpeed = min(max(((self.speed + mate.speed) / 2) * factor, min_val), max_val)
        offSpringSize = min(max(((self.size + mate.size) / 2) * factor, min_val), max_val)
        
        return offSpringSpeed, offSpringSize

    def attempt_reproduction(self):
        """
        Attempt to reproduce with a nearby compatible mate.
        Agents must be mature, of opposite genders, and have sufficient food.
        If both agents want to reproduce, reproduction cost increases.
        """
        global agents_global
        
        potential_mates = self.find_potential_mates()

        if len(potential_mates) == 0:
            return None
        
        for mate in potential_mates:

            # Deduct energy
            self.energy -= (self.energy * 0.4)
            mate.energy -= (mate.energy * 0.4)

            # Create offspring (position somewhere between parents)
            ox = (self.obj.location.x + mate.obj.location.x) / 2
            oy = (self.obj.location.y + mate.obj.location.y) / 2

            offspring = Agent(num=len(agents_global), x=ox, y=oy)
            offspring_speed, offspring_size = self.mutate_parent_traits(mate)

            offspring.speed = offspring_speed
            offspring.size = offspring_size
            offspring.spawn_point = get_coords()

            print("Somebody just reproduced!!")

            self.looking_to_mate = False
            mate.looking_to_mate = False

            # self.set_color()
            # mate.set_color()

            agents_global.append(offspring)
            
            return offspring  # only reproduce once per timestep

        return None
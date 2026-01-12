# EvoSim

An evolutionary simulation built in Blender demonstrating natural selection through reinforcement learning agents in a dynamic 3D environment.

## Overview

  EvoSim is a Python-based artificial life simulation that runs within Blender’s 3D environment. Autonomous agents with heritable traits compete for limited food resources while learning optimal survival strategies using Deep Q-Learning (DQN). Over successive generations, high-performing traits are selected, mutated, and passed down, producing observable evolutionary dynamics.
  
  Agents vary in physical and sensory characteristics such as size, speed, and vision radius. These traits directly influence energy consumption, perception, and survivability, resulting in emergent behaviors and evolving populations.

### Key Features

### Reinforcement Learning

  Each agent is controlled by a DQN-based neural network
  
  Agents learn navigation, foraging, and threat avoidance through reward-based learning
  
  12-dimensional state space representing environmental and internal factors

### Evolutionary Algorithm
  
  Fitness-based parent selection using multi-factor scoring
  
  Z-score normalization across fitness dimensions
  
  Trait inheritance with configurable mutation probability

### Genetic Traits

  Size: Influences energy reserves and visual footprint
  
  Speed: Determines movement capability and inversely scales with size
  
  Vision Radius: Defines detection range for food and predators
  
  Gender and Reproduction: Energy-threshold-based reproduction with probabilistic mating

### Predator System
  
  Optional predator agents introduce additional selection pressure
  
  Encourages adaptive trade-offs between speed, awareness, and energy efficiency

### 3D Visualization
  
  Real-time Blender rendering of agent behavior
  
  Color-coded visualization to reflect dominant traits (e.g., fast vs. large agents)
  
  Clear observation of population-level changes across generations

### Data Logging

  Comprehensive CSV logging of agent traits, behaviors, and fitness metrics
  
  Generational statistics for post-simulation analysis and visualization

## Simulation Mechanics

### Agent Behavior

  Agents make decisions using a 12-dimensional state vector that includes:
  
  Distance and direction to the nearest food source
  
  Distance and direction to the nearest predator
  
  Current energy level
  
  Position relative to biome boundaries

### Evolutionary Cycle

  Cycle duration is defined by a fixed number of simulation frames
  
  Every five cycles, top-performing agents are selected as parents
  
  New agents inherit traits with mutation probability
  
  Fitness is calculated using normalized multi-factor scoring

### Energy System

  Base energy scales with agent traits
  
  Energy depletes through movement and actions
  
  Food consumption restores energy
  
  Agents die when energy reaches zero

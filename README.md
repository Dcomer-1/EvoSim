# Evolution-Simulation

## Comment Formatting

<!-- 
    Short one-sentence summary of what the function does.
    @param param1 short description of param1
    @param param2 short description of param2
    @return short description of the return value 
-->


## Folder Structure

NaturalSelectionSim/
│
├── blender/                    # 🎨 Visual assets (Blender-related)
│   ├── scenes/                 # Saved .blend files or scene setups
│   ├── materials/              # Custom materials, shaders, etc.
│   ├── exports/                # Rendered videos or images
│   └── assets/                 # Models, textures (optional)
│
├── src/                        # 🧠 Core simulation code
│   ├── __init__.py
│   ├── main.py                 # Entry point for running simulation logic
│   ├── biome.py                # Creates or manages environment
│   ├── agent.py                # Agent class and behavior logic
│   ├── genetics.py             # Mutation, crossover, reproduction logic
│   ├── simulation.py           # Main loop for running the simulation
│   ├── render.py               # Blender bpy-based rendering helpers
│   └── utils.py                # Misc utilities (math, random helpers, etc.)
│
├── data/                       # 📊 Simulation data
│   ├── logs/                   # Logs or debug info
│   ├── generations/            # Saved population stats (CSV, JSON, etc.)
│   ├── checkpoints/            # Serialized states (e.g., pickle files)
│   └── analysis/               # Post-processing scripts, graphs
│
├── docs/                       # 📝 Documentation
│   ├── design.md               # Project design and notes
│   ├── roadmap.md              # Future improvements
│   └── references.md           # Research papers, videos, sources
│
├── tests/                      # 🧪 Unit tests
│   ├── test_agent.py
│   ├── test_genetics.py
│   └── test_simulation.py
│
├── requirements.txt            # Python dependencies
├── run_in_blender.py           # Wrapper script to run simulation inside Blender
├── README.md                   # Overview and setup guide
└── .gitignore
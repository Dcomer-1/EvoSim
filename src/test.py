from pathlib import Path
import bpy


print(str(Path(bpy.path.abspath("//")).resolve().parent.parent))
# Theo, built with the roblox-story-kit skill's own Blender engine.
# Uses rbx.chars.Char (the kit's R6 rig: cube head w/ layered face atlas,
# spiky procedural hair, block torso/arms/legs) + rbx.world sky/sun +
# rbx.core Cam. Run: ~/blender/blender -b --factory-startup -P make_theo.py
# (from ~/RobloxStories). Renders one 1080x1350 still with Eevee.
import os
import sys

WS = os.path.dirname(os.path.abspath(__file__))
if WS not in sys.path:
    sys.path.insert(0, WS)

import bpy  # noqa: E402
from rbx import core, chars, acting, world as W  # noqa: E402,F401  (acting import installs the layered-face patch)
from rbx.core import reset, setup_render, Cam, orbit_pos, mat, hexc, box, plane  # noqa: E402

OUT = os.path.expanduser("~/workspace/your_files/in-this-town-theo/roblox-character/roblox-theo-kit.png")

reset()
setup_render(1, 1, res=(1080, 1350), samples=16, pct=100, blur=False)
W.sky()
W.sun()

# Ground: green lawn + grey sidewalk strip in front of him.
# (Camera sits on the -Y side looking toward +Y, so the houses go at +Y,
# behind the character — the first render put them at -Y, behind the lens.)
lawn = plane("lawn", 40, 40, (0, 0, 0), mat("grass", hexc("#6fae5e"), 0.9))
walk = plane("walk", 40, 5, (0, 4.5, 0.01), mat("walk", hexc("#b9b9b4"), 0.9))

# Two simple colourful houses behind him (skill-style blocky houses)
house1 = box("house1", (4, 3, 3.5), (-5.5, 8, 1.5), mat("h1", hexc("#f2c14e"), 0.7), 0.05)
roof1 = box("roof1", (4.6, 0.5, 4.1), (-5.5, 8, 3.25), mat("r1", hexc("#c65a3c"), 0.7), 0.05)
house2 = box("house2", (4, 3, 3.5), (5.5, 8.5, 1.5), mat("h2", hexc("#7fb8e8"), 0.7), 0.05)
roof2 = box("roof2", (4.6, 0.5, 4.1), (5.5, 8.5, 3.25), mat("r2", hexc("#2b4a7a"), 0.7), 0.05)

# --- THEO, from the kit's Char spec ---
# skin light peach, blue hoodie shirt, navy pants, brown spiky hair,
# "kid" layered face (kid_eyes/kid_mouth atlases), long sleeves, kid scale.
theo = chars.Char(
    "Theo",
    skin="#f2c79b",
    shirt="#2f6fd0",
    pants="#2b3a55",
    hair="spiky",
    hair_color="#5a3a22",
    face="kid",
    sleeves="long",
    scale=0.88,
)
# "smile" (normal eyes + smile mouth) reads as Theo; "happy" gave him
# huge shocked white eyes. Wave arm at 95 deg so it is horizontal, not
# up in front of the face.
theo.face(0, "smile")
theo.pose(0, armL=(0, 8), armR=(95, 30), head=(0, 0, 0))
theo.breathe(0.5)

# Camera: front 3/4, whole body in frame. Character is ~5.3 tall with hair
# spikes at scale 0.88, so dist 10 at lens 35 (visible height ~6.9).
cam = Cam("Cam", lens=35)
cam.key(0, loc=orbit_pos((0, 0, 2.6), 10, 12, 5), target=(0, 0, 2.6), lens=35)

sc = bpy.context.scene
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("WROTE", OUT)

"""theo-soup: "In This Town - The Boy Who Left Soup on the Step".
Original fiction by Muse. 40 shots keyed to script word indices (384 words,
narration: Piper en_US-danny-low, ~115 s, audio/words.json).
Theo, 9, leaves soup for Mr. Bram, the "monster" at the end of the street.
Built with the roblox-story-kit engine only (rbx.chars / rbx.story / rbx.world).
Render on GitHub: python tools/blend.py theo-soup final  (see .github/workflows/render.yml)
"""
from shotkit import *
from rbx import story
from rbx.story import *
import math, random
from mathutils import Vector

V = Video(__file__)
story.bind(V)

# ------------------------------------------------------------------ places
THEO_HOUSE = (-8.0, -26.0, 0.0)
BRAM_HOUSE = (16.0, -26.0, 0.0)
STREET_Y = -30.0


def street(mode="day"):
    """The town street (school, roads, houses) in day / dusk / night light."""
    if mode == "night":
        world((0.06, 0.08, 0.16), 0.5)
        W.sun(1.2, rot=(55, 0, 25))
        light("moon", "AREA", (10, -20, 25), 800, (0.6, 0.7, 1.0), 6, target=(0, -30, 0))
    elif mode == "dusk":
        W.sky(1.0, top=(0.12, 0.16, 0.45), bottom=(0.98, 0.62, 0.35))
        W.sun(2.5, rot=(25, 0, 40))
    else:
        W.sky(1.0)
        W.sun(4.0, rot=(48, 0, 35))
    return W.town()


def porch_light(x, y, t0, t1, energy=900):
    """Warm porch light over a door (night shots)."""
    return light(f"porch{x}", "POINT", (x, y - 4.5, 4.5), energy, (1.0, 0.8, 0.5), 1.0)


def house(name, loc, wall, roof, lit=True):
    """A small blocky house facing the street (-Y). Returns door pivot + windows."""
    x, y, z = loc
    c = collection(name + "_coll")
    box(name + "_main", (7, 6, 5.5), (x, y, 2.75), mat(name + "_wall", hexc(wall), 0.7), 0.15, coll=c)
    box(name + "_roof", (7.8, 6.8, 0.9), (x, y, 5.9), mat(name + "_roof", hexc(roof), 0.7), 0.2, coll=c)
    piv = empty(name + "_doorpiv", (x - 0.9, y - 3.0, 2.1), coll=c)
    box(name + "_door", (1.8, 0.18, 4.2), (0.9, 0, 0), mat(name + "_door", hexc("#6a4a2a"), 0.6), 0.03,
        parent=piv, coll=c)
    sphere(name + "_knob", 0.09, (1.55, -0.15, 0), mat(name + "_knob", hexc("#e2b23a"), 0.3, metal=0.6),
           parent=piv, coll=c)
    box(name + "_step", (3.4, 1.4, 0.35), (x, y - 3.6, 0.18), mat(name + "_step", hexc("#b9b9b4"), 0.9),
        0.05, coll=c)
    m_lit = mat(name + "_winlit", hexc("#ffd27a"), 0.4, emit=hexc("#ffca5a"), estr=3.0)
    m_dark = mat(name + "_windark", hexc("#2a2d36"), 0.6)
    lit_wins, dark_wins = [], []
    for sx in (-2.2, 2.2):
        lw = box(name + f"_winlit{sx}", (1.6, 0.12, 1.6), (x + sx, y - 3.02, 3.2), m_lit, 0.02, coll=c)
        dw = box(name + f"_windark{sx}", (1.6, 0.12, 1.6), (x + sx, y - 3.02, 3.2), m_dark, 0.02, coll=c)
        sets.set_obj_visible(dw, 0, False)
        lit_wins.append(lw)
        dark_wins.append(dw)
    if not lit:
        for lw in lit_wins:
            sets.set_obj_visible(lw, 0, False)
        for dw in dark_wins:
            sets.set_obj_visible(dw, 0, True)
    return dict(coll=c, door_piv=piv, lit=lit_wins, dark=dark_wins, step=(x, y - 3.6, 0.35))


def open_door(piv, t_closed, t_open):
    """Swing a house door open (hinge on its left edge)."""
    piv.rotation_euler[2] = 0.0
    piv.keyframe_insert("rotation_euler", index=2, frame=F(t_closed))
    piv.rotation_euler[2] = math.radians(-100)
    piv.keyframe_insert("rotation_euler", index=2, frame=F(t_open))


def room(wall="#8a6a4a", floor="#6e4229"):
    """A plain warm interior: floor + back/side walls + soft key light."""
    c = collection("ROOM")
    box("rm_floor", (16, 14, 0.4), (0, 0, -0.2), mat("rm_floor", hexc(floor), 0.8), 0, coll=c)
    box("rm_back", (16, 0.5, 9), (0, 6, 4.5), mat("rm_wall", hexc(wall), 0.9), 0, coll=c)
    box("rm_left", (0.5, 14, 9), (-8, 0, 4.5), mat("rm_wall", hexc(wall), 0.9), 0, coll=c)
    box("rm_right", (0.5, 14, 9), (8, 0, 4.5), mat("rm_wall", hexc(wall), 0.9), 0, coll=c)
    light("rm_key", "AREA", (0, -4, 8), 2500, (1.0, 0.9, 0.75), 5, coll=c, target=(0, 0, 2))
    light("rm_fill", "AREA", (-4, -2, 6), 1200, (1.0, 0.95, 0.85), 4, coll=c, target=(0, 2, 2))
    return c


def table(loc=(0, 2, 0)):
    """A wooden table with four legs."""
    x, y, z = loc
    box("tb_top", (5.5, 2.8, 0.3), (x, y, 1.9), mat("tb_wood", hexc("#6e4229"), 0.7), 0.05)
    for sx in (-2.5, 2.5):
        for sy in (-1.1, 1.1):
            box(f"tb_leg{sx}{sy}", (0.3, 0.3, 1.9), (x + sx, y + sy, 0.95),
                mat("tb_wood", hexc("#6e4229"), 0.7), 0.03)


# ------------------------------------------------------------------ props
def soup_bowl(name, loc, parent=None, coll=None, full=True):
    """A bowl of soup (cream bowl, orange soup). loc is local when parented.
    full=False makes an empty bowl. Returns the bowl object (for visibility keys)."""
    b = cyl(name + "_bowl", 0.55, 0.4, (loc[0], loc[1], loc[2] + 0.2),
            mat(name + "_bowl", hexc("#f4f4f4"), 0.4), 20, parent=parent, coll=coll)
    if full:
        cyl(name + "_soup", 0.45, 0.1, (loc[0], loc[1], loc[2] + 0.36),
            mat(name + "_soup", hexc("#e8862e"), 0.3, emit=hexc("#e8862e"), estr=0.4), 20,
            parent=parent, coll=coll)
    return b


def gift(name, kind, loc, coll=None):
    """One of the small things Mr. Bram leaves: a button, a marble, a flower."""
    if kind == "button":
        return cyl(name, 0.28, 0.09, loc, mat(name + "_m", hexc("#c65a3c"), 0.5), 16, coll=coll)
    if kind == "marble":
        return sphere(name, 0.22, loc, mat(name + "_m", hexc("#3f7fd9"), 0.15, coat=0.8), coll=coll)
    cyl(name + "_stem", 0.05, 0.9, (loc[0], loc[1], loc[2] + 0.45),
        mat(name + "_stem", hexc("#3f8f3a"), 0.8), 8, coll=coll)
    return sphere(name, 0.22, (loc[0], loc[1], loc[2] + 1.0),
                  mat(name + "_m", hexc("#f09ac2"), 0.5), coll=coll)


# ------------------------------------------------------------------ cast
def theo(t0, t1, expr="neutral", **kw):
    return story._live(chars.Char("Theo", skin="#f2c79b", shirt="#2f6fd0", pants="#2b3a55",
                                  hair="spiky", hair_color="#5a3a22", face="kid", sleeves="long",
                                  scale=0.88, **kw), t0, t1, expr)


def bram(t0, t1, expr="neutral", **kw):
    return story._live(chars.Char("MrBram", skin="#e8cdb0", shirt="#6f6a63", pants="#3a3a40",
                                  hair="short", hair_color="#d8d8d8", face="plain", sleeves="long",
                                  extras=("beard",), scale=1.06, **kw), t0, t1, expr)


def young_bram(t0, t1, expr="happy", **kw):
    return story._live(chars.Char("YoungBram", skin="#f2c79b", shirt="#f4f4f4", pants="#2a2d36",
                                  hair="short", hair_color="#2a1a10", face="hero", sleeves="long",
                                  scale=1.05, **kw), t0, t1, expr)


def mum(t0, t1, expr="smile", **kw):
    return story._live(chars.Char("Mum", skin="#f2dbc6", shirt="#c86a8a", pants="#4a3f50",
                                  hair="bun", hair_color="#5a3a22", face="girl", sleeves="long",
                                  scale=1.0, **kw), t0, t1, expr)


def cane(ch):
    """Mr. Bram's walking cane, in his right hand."""
    return cyl(ch.name + "_cane", 0.07, 2.6, (0, 0, -1.3), mat("cane", hexc("#6a4a2a"), 0.6), 10,
               parent=ch.shR, coll=ch.coll)


# ================================================================== HOOK
@S(1, 0, 6, "HOOK: at six, every door in town locks")
def s01(t0, t1):
    street("dusk")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    T = theo(t0, t1, "neutral")
    T.pose(t0, loc=(0, -32, 0), rot=0)
    for i, (p0, p1) in enumerate((((12, -32, 0), (16, -29.5, 0)), ((-14, -33, 0), (-10, -29.5, 0)))):
        k = townie(10 + i, t0, t1, "neutral")
        k.walk(t0, t1, p0, p1, rate=2.4)
    lips(T, t0, t1)
    cam = Cam()
    cam.push(t0, t1, (0, -30, 4.5), 15.0, 11.0, yaw=0, pitch=6, lens=24, fstop=8)
    cam.handheld(0.6)
    sfx(t0 + 0.1, "door", 0.6)
    sfx(w(4) - 0.05, "click", 0.7)


@S(2, 6, 11, "...except me: Theo, smiling, with his bowl")
def s02(t0, t1):
    street("dusk")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    T = theo(t0, t1, "smile")
    T.pose(t0, loc=(-8, -31.5, 0), rot=0)
    T.act(t0, "hold", 1.0)
    soup_bowl("bowl", (0, -1.2, 2.4), parent=T.root)
    lips(T, t0, t1)
    T.face(w(9), "smile")
    cam = Cam()
    cam.push(t0, t1, up((-8, -31.5, 0), 4.0), 5.5, 4.0, yaw=0, pitch=2, lens=32, fstop=4)
    cam.handheld(0.5)


@S(3, 11, 14, "Knock. Knock. Knock.")
def s03(t0, t1):
    street("dusk")
    H = house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    T = theo(t0, t1, "neutral")
    T.pose(t0, loc=(-8, -31.2, 0), rot=180)
    for tk in (w(11), w(12), w(13)):
        T.pose(tk - 0.12, armR=(50, 5))
        T.pose(tk, armR=(92, 5))
        sfx(tk, "thud", 0.5)
    cam = Cam()
    cam.push(t0, t1, (-8, -29, 2.6), 3.6, 3.0, yaw=0, pitch=0, lens=36, fstop=4)
    cam.handheld(0.4)


# ================================================================== THE RULE
@S(4, 14, 22, "You see, at six o'clock, every door locks")
def s04(t0, t1):
    street("dusk")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    T = theo(t0, t1, "neutral")
    T.pose(t0, loc=(0, -32, 0), rot=0)
    lips(T, t0, t1)
    for i, (p0, p1) in enumerate((((10, -34, 0), (14, -30, 0)), ((-12, -35, 0), (-16, -30.5, 0)),
                                  ((20, -33, 0), (24, -30, 0)))):
        k = townie(20 + i, t0, t1, "neutral")
        k.walk(t0, t1, p0, p1, rate=2.4)
    cam = Cam()
    cam.push(t0, t1, (2, -31, 4.5), 13.0, 10.0, yaw=0, pitch=8, lens=24, fstop=8)
    cam.handheld(0.7)
    sfx(w(21) - 0.05, "click", 0.6)


@S(5, 22, 25, "Click, click, click: a lock, up close")
def s05(t0, t1):
    street("dusk")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    k = townie(30, t0, t1, "neutral")
    k.pose(t0, loc=(-6.2, -30.8, 0), rot=facing((-6.2, -30.8), (-8, -26)))
    k.pose(t0, armR=(70, -10))
    for tk in (w(22), w(23), w(24)):
        k.pose(tk - 0.06, armR=(70, -10))
        k.pose(tk, armR=(78, -10))
        sfx(tk, "click", 0.8)
    cam = Cam()
    cam.push(t0, t1, (-7.4, -29.2, 2.4), 3.4, 2.7, yaw=0, pitch=0, lens=36, fstop=3)
    cam.handheld(0.4)


@S(6, 25, 36, "Because of the old man at the end of the street")
def s06(t0, t1):
    street("dusk")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    B = bram(t0, t1, "neutral")
    B.pose(t0, loc=(16, -29.8, 0), rot=0)
    B.pose(t0, torso=(0, 8, 0), head=(0, 6, 0))
    cam = Cam()
    cam.key(t0, (-24, -36, 6), (16, -26, 3), lens=28, focus=42.0, fstop=8)
    cam.key(t1, (-16, -34, 5.5), (16, -26, 3.2), lens=30, focus=34.0, fstop=8)
    cam.handheld(0.6)
    sfx(t0 + 0.2, "wind", 0.4, dur=t1 - t0)


@S(7, 36, 44, "Mr. Bram. Everybody says he is a monster.")
def s07(t0, t1):
    street("dusk")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    B = bram(t0, t1, "neutral")
    B.pose(t0, loc=(16, -29.8, 0), rot=0)
    tg = w(38)
    ks = []
    for i, p in enumerate(((-2, -33, 0), (1.5, -33.5, 0))):
        k = townie(40 + i, t0, t1, "neutral")
        k.pose(t0, loc=p, rot=facing(p, (-0.2, -33.2)))
        ks.append(k)
    for k in ks:
        k.face(tg, "worried")
        lips(k, tg, t1)
    cam = Cam()
    cam.key(t0, (16, -36, 5.0), (16, -29, 4.6), lens=30, focus=7.0, fstop=4)
    cam.key(tg, (0, -38, 4.5), (0, -33, 4.0), lens=28, focus=6.0, fstop=4)
    cam.key(t1, (0, -37, 4.5), (0, -33, 4.2), lens=28, focus=6.0, fstop=4)
    cam.handheld(0.7)


@S(8, 44, 50, "He shouts. He scares the kids.")
def s08(t0, t1):
    street("dusk")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    B = bram(t0, t1, "angry")
    B.pose(t0, loc=(16, -29.8, 0), rot=0)
    B.pose(t0, armL=(60, 30), armR=(60, -30))
    B.face(t0, eyes="angry", mouth="scream")
    lips(B, t0, w(46), "shout")
    tr = w(46)
    k = townie(50, t0, t1, "scared")
    k.run(tr, t1, (10, -30, 0), (-8, -36, 0), rate=3.6)
    cam = Cam()
    cam.push(t0, t1, (16, -29, 4.8), 6.5, 5.0, yaw=0, pitch=4, lens=28, fstop=4)
    cam.crash(t0 + 0.05, 24, 32, 0.08)
    cam.handheld(1.2)
    sfx(tr, "gasp", 0.6)
    sfx(tr + 0.1, "footsteps", 0.7)


@S(9, 50, 60, "So everybody locks their door. And nobody talks to him.")
def s09(t0, t1):
    street("dusk")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    B = bram(t0, t1, "neutral")
    B.pose(t0, loc=(16, -29.8, 0), rot=0)
    B.act(t0, "slump", 1.0)
    B.face(t0, eyes="half", mouth="flat")
    cam = Cam()
    cam.push(t0, t1, (16, -30, 4.6), 9.0, 6.5, yaw=0, pitch=4, lens=26, fstop=5)
    cam.handheld(0.5)
    sfx(t0 + 0.1, "crickets", 0.5, dur=t1 - t0)


# ================================================================== THE SOUP
@S(10, 60, 73, "Except me. Every night, I put a bowl of soup on my step.")
def s10(t0, t1):
    street("night")
    H = house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    porch_light(-8, -26, t0, t1)
    T = theo(t0, t1, "smile")
    carry = soup_bowl("carry", (0, -1.2, 2.4), parent=T.root)
    step_bowl = soup_bowl("stepbowl", (-8, -29.6, 0.35))
    sets.set_obj_visible(step_bowl, t0, False)
    tp = w(67)
    T.walk(t0, tp, (-8, -28.5, 0), (-8, -31.2, 0), rate=2.0)
    sets.set_obj_visible(carry, tp - 1.0 / 30, True)
    sets.set_obj_visible(carry, tp, False)
    sets.set_obj_visible(step_bowl, tp, True)
    T.pose(tp + 0.1, armL=(40, 10), armR=(40, 10))
    lips(T, t0, t1)
    cam = Cam()
    cam.push(t0, t1, (-8, -31, 4.2), 8.0, 6.0, yaw=0, pitch=4, lens=28, fstop=4)
    cam.handheld(0.6)
    sfx(tp, "place", 0.7)


@S(11, 73, 79, "My mum taught me one thing.")
def s11(t0, t1):
    room(wall="#c98a6a")
    table((0, 2, 0))
    soup_bowl("bowl", (0, 2, 2.05))
    M = mum(t0, t1, "smile")
    M.pose(t0, loc=(-1.5, 4.5, 0), rot=facing((-1.5, 4.5), (1.5, 2.5)))
    M.act(t0, "lean", 0.8)
    lips(M, t0, t1)
    T = theo(t0, t1, "neutral")
    T.pose(t0, loc=(1.5, 2.5, 0), rot=facing((1.5, 2.5), (-1.5, 4.5)))
    T.pose(t0, head=(0, -12, 0))
    cam = Cam()
    cam.push(t0, t1, (0, 3.5, 4.6), 7.5, 5.5, yaw=0, pitch=4, lens=28, fstop=4)
    cam.handheld(0.5)


@S(12, 79, 88, "If someone is scary, maybe they are just hungry.")
def s12(t0, t1):
    street("night")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    porch_light(-8, -26, t0, t1)
    soup_bowl("stepbowl", (-8, -29.6, 0.35))
    T = theo(t0, t1, "neutral")
    T.pose(t0, loc=(-8, -32.5, 0), rot=0)
    T.act(t0, "think", 1.0)
    T.face(w(84), "smile")
    lips(T, t0, t1)
    cam = Cam()
    cam.push(t0, t1, up((-8, -32.5, 0), 4.2), 4.8, 3.4, yaw=0, pitch=2, lens=34, fstop=3)
    cam.handheld(0.5)


@S(13, 88, 93, "So I leave the soup.")
def s13(t0, t1):
    street("dusk")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    T = theo(t0, t1, "neutral")
    carry = soup_bowl("carry", (0, -1.2, 2.4), parent=T.root)
    step_bowl = soup_bowl("stepbowl", (-8, -29.6, 0.35))
    sets.set_obj_visible(step_bowl, t0, False)
    tp = w(90)
    T.walk(t0, tp, (-8, -28.5, 0), (-8, -31.2, 0), rate=2.0)
    sets.set_obj_visible(carry, tp - 1.0 / 30, True)
    sets.set_obj_visible(carry, tp, False)
    sets.set_obj_visible(step_bowl, tp, True)
    lips(T, t0, t1)
    cam = Cam()
    cam.push(t0, t1, (-2, -36, 5.0), 10.0, 8.0, yaw=-10, pitch=6, lens=26, fstop=5)
    cam.handheld(0.6)
    sfx(tp, "place", 0.7)


@S(14, 93, 115, "And every morning, the bowl is empty... a button. A marble. A flower.")
def s14(t0, t1):
    street("day")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    soup_bowl("emptybowl", (-8, -29.6, 0.35), full=False)
    soup_bowl("bowl_btn", (-9.2, -31.2, 0.35), full=False)
    gift("gift_btn", "button", (-9.2, -31.2, 0.75))
    soup_bowl("bowl_mrb", (-8, -31.2, 0.35), full=False)
    gift("gift_mrb", "marble", (-8, -31.2, 0.75))
    soup_bowl("bowl_flw", (-6.8, -31.2, 0.35), full=False)
    gift("gift_flw", "flower", (-6.8, -31.2, 0.55))
    T = theo(t0, t1, "happy")
    T.pose(t0, loc=(-10.8, -31.5, 0), rot=facing((-10.8, -31.5), (-8, -31.2)))
    T.act(w(100), "lean", 0.7)
    T.face(w(110), "joy")
    cam = Cam()
    cam.key(t0, (-8, -34.5, 2.2), (-8, -29.8, 0.8), lens=32, focus=5.0, fstop=3)
    cam.key(w(109), (-9.2, -34.5, 2.0), (-9.2, -31.2, 0.9), lens=32, focus=3.5, fstop=3)
    cam.key(w(111), (-8, -34.5, 2.0), (-8, -31.2, 0.9), lens=32, focus=3.5, fstop=3)
    cam.key(w(113), (-6.8, -34.5, 2.0), (-6.8, -31.2, 1.0), lens=32, focus=3.5, fstop=3)
    cam.key(t1, (-8, -35, 3.5), (-8, -31, 1.2), lens=30, focus=4.5, fstop=3)
    cam.handheld(0.5)
    sfx(w(110), "sparkle", 0.6)
    sfx(w(112), "sparkle", 0.6)
    sfx(w(114), "sparkle", 0.6)


# ================================================================== THE NIGHT I STAYED UP
@S(15, 115, 126, "Then one night, I stayed up. I hid behind the curtain.")
def s15(t0, t1):
    room(wall="#7a6a8a")
    card("window", 2.6, 2.6, (0, 5.72, 3.6), mat("night_sky", (0.05, 0.07, 0.2), 0.9), "-Y")
    box("curtain_l", (0.7, 0.3, 3.2), (-1.6, 5.6, 3.4), mat("curtain", hexc("#8e1b25"), 0.8), 0.1)
    box("curtain_r", (0.7, 0.3, 3.2), (1.6, 5.6, 3.4), mat("curtain", hexc("#8e1b25"), 0.8), 0.1)
    T = theo(t0, t1, "worried")
    T.pose(t0, loc=(0.9, 4.6, 0), rot=180)
    T.pose(t0, head=(0, -6, -10))
    th = w(122)
    T.pose(th, loc=(1.35, 4.9, 0), head=(0, -4, -18))
    lips(T, t0, t1)
    cam = Cam()
    cam.push(t0, t1, (0.5, -3, 3.8), 7.0, 5.5, yaw=0, pitch=2, lens=30, fstop=4)
    cam.handheld(0.6)


@S(16, 126, 132, "And I saw him. Mr. Bram.")
def s16(t0, t1):
    street("night")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    porch_light(16, -26, t0, t1, energy=500)
    B = bram(t0, t1, "neutral")
    cane(B)
    B.pose(t0, torso=(0, 12, 0), head=(0, 8, 0))
    B.walk(t0, t1, (10, -30, 0), (2, -30, 0), rate=1.6, swing=18, arm=14)
    B.pose(t1, torso=(0, 12, 0), head=(0, 8, 0))
    cam = Cam()
    cam.push(t0, t1, (6, -36, 3.5), 8.0, 6.0, yaw=0, pitch=2, lens=30, fstop=4)
    cam.handheld(0.8)
    sfx(t0 + 0.1, "footsteps", 0.5)


@S(17, 132, 144, "He was not a monster. He was old. And thin. And shaking.")
def s17(t0, t1):
    street("night")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    porch_light(16, -26, t0, t1, energy=500)
    B = bram(t0, t1, "neutral")
    cane(B)
    B.pose(t0, loc=(16, -31.5, 0), rot=0, torso=(0, 10, 0))
    B.face(t0, eyes="half", mouth="flat")
    noise(B.hip, "rotation_euler", 2, 0.05, 2)
    noise(B.neck, "rotation_euler", 0, 0.04, 3)
    B.face(w(141), eyes="worried", mouth="flat")
    cam = Cam()
    cam.push(t0, t1, up((16, -31.5, 0), 4.6), 5.5, 3.8, yaw=0, pitch=2, lens=32, fstop=3)
    cam.handheld(0.7)


@S(18, 144, 156, "He ate the soup like it was his first meal in days.")
def s18(t0, t1):
    street("night")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    porch_light(-8, -26, t0, t1)
    soup_bowl("stepbowl", (-8, -29.6, 0.35))
    B = bram(t0, t1, "neutral")
    B.pose(t0, loc=(-8, -31.8, 0), rot=180, torso=(0, 26, 0), head=(0, 18, 0),
           armL=(55, 10), armR=(55, -10))
    B.face(t0, eyes="half", mouth="talk")
    for i in range(4):
        tb = t0 + 0.4 + i * 0.7
        B.pose(tb, torso=(0, 30, 0), head=(0, 24, 0))
        B.pose(tb + 0.35, torso=(0, 20, 0), head=(0, 12, 0))
    cam = Cam()
    cam.push(t0, t1, (-8, -34.5, 2.6), 4.5, 3.4, yaw=0, pitch=6, lens=32, fstop=3)
    cam.handheld(0.6)


@S(19, 156, 164, "And he put a marble in the bowl. Because that was all he had.")
def s19(t0, t1):
    street("night")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    porch_light(-8, -26, t0, t1)
    step_bowl = soup_bowl("stepbowl", (-8, -29.6, 0.35), full=False)
    bowl_mrb = gift("bowl_mrb", "marble", (-8, -29.6, 0.75))
    sets.set_obj_visible(bowl_mrb, t0, False)
    B = bram(t0, t1, "worried")
    hand_mrb = gift("hand_mrb", "marble", (0, 0, -1.35), coll=B.coll)
    hand_mrb.parent = B.shR
    B.pose(t0, loc=(-8, -31.8, 0), rot=180, torso=(0, 22, 0), armR=(65, -5))
    tp = w(160)
    B.pose(tp, armR=(85, -5))
    sets.set_obj_visible(hand_mrb, tp - 1.0 / 30, True)
    sets.set_obj_visible(hand_mrb, tp, False)
    sets.set_obj_visible(bowl_mrb, tp, True)
    B.face(w(167), "smile")
    cam = Cam()
    cam.push(t0, t1, (-8, -34, 2.2), 3.8, 3.0, yaw=0, pitch=8, lens=34, fstop=3)
    cam.handheld(0.5)
    sfx(tp, "clink", 0.7)


@S(20, 164, 175, "And he whispered, thank you.")
def s20(t0, t1):
    street("night")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    porch_light(-8, -26, t0, t1)
    B = bram(t0, t1, "neutral")
    B.pose(t0, loc=(-8, -31.8, 0), rot=180, torso=(0, 10, 0))
    tw = w(172)
    look_at(B, tw, (-8, -26, 4.0))
    B.face(tw, eyes="normal", mouth="smile")
    lips(B, tw, t1)
    cam = Cam()
    cam.push(t0, t1, (-8, -34.5, 3.0), 5.5, 4.2, yaw=0, pitch=6, lens=32, fstop=3)
    cam.handheld(0.5)
    sfx(tw, "gasp", 0.4)


# ================================================================== THE TOWN STOPS ME
@S(21, 175, 185, "Then the town found out. They told me to stop.")
def s21(t0, t1):
    street("dusk")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    T = theo(t0, t1, "worried")
    T.pose(t0, loc=(0, -32, 0), rot=0)
    T.act(w(181), "slump", 1.0)
    for i, p in enumerate(((-3, -30.5, 0), (3, -30.5, 0), (0, -28.5, 0))):
        k = townie(60 + i, t0, t1, "angry")
        k.pose(t0, loc=p, rot=facing(p, (0, -32)))
        k.act(t0, "cross", 1.0)
    k0 = townie(63, t0, t1, "angry")
    k0.pose(t0, loc=(-3, -30.5, 0), rot=facing((-3, -30.5), (0, -32)))
    k0.act(t0 + 0.2, "point", 1.0)
    lips(T, t0, t1)
    cam = Cam()
    cam.push(t0, t1, (0, -32, 4.4), 8.0, 5.5, yaw=0, pitch=4, lens=28, fstop=4)
    cam.handheld(0.9)
    sfx(t0 + 0.1, "crowd", 0.5)


@S(22, 185, 191, "They locked my door for me.")
def s22(t0, t1):
    street("dusk")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    k = townie(70, t0, t1, "neutral")
    k.pose(t0, loc=(-6.2, -30.8, 0), rot=facing((-6.2, -30.8), (-8, -26)))
    k.pose(t0, armR=(70, -10))
    tk = w(186)
    k.pose(tk - 0.06, armR=(70, -10))
    k.pose(tk, armR=(80, -10))
    sfx(tk, "click", 0.9)
    T = theo(t0, t1, "worried")
    T.pose(t0, loc=(-11, -32.5, 0), rot=facing((-11, -32.5), (-6.2, -30.8)))
    cam = Cam()
    cam.push(t0, t1, (-7.4, -29.2, 2.6), 4.5, 3.6, yaw=0, pitch=0, lens=32, fstop=3)
    cam.handheld(0.6)


@S(23, 191, 196, "They took my soup away.")
def s23(t0, t1):
    street("dusk")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    k = townie(71, t0, t1, "neutral")
    soup_bowl("taken", (0, -1.2, 2.4), parent=k.root)
    k.walk(t0, t1, (-8, -31.2, 0), (-20, -34, 0), rate=2.4)
    T = theo(t0, t1, "worried")
    T.pose(t0, loc=(-6, -32.5, 0), rot=facing((-6, -32.5), (-8, -31.2)))
    T.act(w(193), "reach", 1.0)
    cam = Cam()
    cam.track(k, t0, t1, offset=(3.0, -6.0, 1.5), look_up=4.0, lens=26, fstop=4)
    cam.handheld(0.8)
    sfx(t0 + 0.1, "footsteps", 0.6)


@S(24, 196, 205, "And the next morning, Mr. Bram's house went dark.")
def s24(t0, t1):
    street("day")
    H = house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=True)
    td = w(203)
    for lw in H["lit"]:
        sets.set_obj_visible(lw, td, False)
    for dw in H["dark"]:
        sets.set_obj_visible(dw, td, True)
    T = theo(t0, t1, "worried")
    T.pose(t0, loc=(2, -33, 0), rot=facing((2, -33), (16, -26)))
    cam = Cam()
    cam.push(t0, t1, (16, -29, 3.5), 10.0, 7.5, yaw=0, pitch=4, lens=28, fstop=5)
    cam.handheld(0.5)
    sfx(td, "door", 0.4)


@S(25, 205, 217, "And I thought: that is it. I scared him away. For good.")
def s25(t0, t1):
    street("dusk")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    T = theo(t0, t1, "neutral")
    T.pose(t0, loc=(4, -32, 0), rot=0)
    T.act(t0, "slump", 1.0)
    T.face(t0, eyes="half", mouth="flat")
    lips(T, t0, t1)
    cam = Cam()
    cam.push(t0, t1, (4, -32, 4.4), 8.0, 5.0, yaw=0, pitch=4, lens=30, fstop=4)
    cam.handheld(0.5)
    sfx(t0 + 0.2, "crickets", 0.4, dur=t1 - t0)


# ================================================================== THE PEAK
@S(26, 217, 229, "So the next night, I did not leave soup on my step.")
def s26(t0, t1):
    street("night")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    porch_light(-8, -26, t0, t1)
    T = theo(t0, t1, "neutral")
    T.pose(t0, loc=(-8, -31.5, 0), rot=0)
    T.face(w(222), "determined")
    T.pose(w(222), head=(0, -8, 0))
    lips(T, t0, t1)
    cam = Cam()
    cam.push(t0, t1, (-8, -31, 4.2), 7.5, 5.5, yaw=0, pitch=4, lens=28, fstop=4)
    cam.handheld(0.6)


@S(27, 229, 239, "I took the soup to his door. And I knocked.")
def s27(t0, t1):
    street("night")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    porch_light(16, -26, t0, t1, energy=500)
    T = theo(t0, t1, "determined")
    soup_bowl("carry", (0, -1.2, 2.4), parent=T.root)
    T.walk(t0, t1, (-8, -31.2, 0), (13, -31.2, 0), rate=2.6, swing=18, arm=14)
    cam = Cam()
    cam.track(T, t0, t1, offset=(3.0, -6.0, 1.5), look_up=4.0, lens=26, fstop=4)
    cam.handheld(0.9)
    sfx(t0 + 0.1, "footsteps", 0.7)


@S(28, 239, 242, "Knock. Knock. Knock. (at Mr. Bram's door)")
def s28(t0, t1):
    street("night")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    porch_light(16, -26, t0, t1, energy=500)
    T = theo(t0, t1, "determined")
    T.pose(t0, loc=(16, -31.2, 0), rot=180)
    for tk in (w(239), w(240), w(241)):
        T.pose(tk - 0.12, armR=(50, 5))
        T.pose(tk, armR=(92, 5))
        sfx(tk, "thud", 0.5)
    cam = Cam()
    cam.push(t0, t1, (16, -29, 2.6), 3.6, 3.0, yaw=0, pitch=0, lens=36, fstop=4)
    cam.handheld(0.4)


@S(29, 242, 250, "And the door opened. And Mr. Bram cried.")
def s29(t0, t1):
    street("night")
    H = house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=True)
    porch_light(16, -26, t0, t1, energy=500)
    open_door(H["door_piv"], t0, w(245))
    sfx(w(245), "door", 0.8)
    B = bram(t0, t1, "neutral")
    B.pose(t0, loc=(16, -29.5, 0), rot=0)
    B.face(w(249), "cry")
    T = theo(t0, t1, "neutral")
    T.pose(t0, loc=(16, -32.5, 0), rot=0)
    T.face(w(244), "gasp")
    cam = Cam()
    cam.key(t0, (16, -36, 4.5), (16, -29, 3.0), lens=30, focus=7.0, fstop=4)
    cam.key(w(247), (16, -35, 4.8), (16, -29.5, 4.6), lens=30, focus=6.0, fstop=3)
    cam.key(t1, (16, -34.5, 4.8), (16, -29.5, 4.6), lens=30, focus=6.0, fstop=3)
    cam.handheld(0.7)
    sfx(w(249), "aww", 0.7)


@S(30, 250, 268, "Inside: the whole house was full of buttons, and marbles, and flowers.")
def s30(t0, t1):
    room(wall="#6a5a4a")
    rnd = random.Random(30)
    for j, z in enumerate((2.5, 4.0, 5.5)):
        box(f"shelf{j}", (10, 0.8, 0.25), (0, 5.6, z), mat(f"shelf{j}", hexc("#4a3423"), 0.7), 0.05)
        for i in range(9):
            x = -4.4 + i * 1.1 + rnd.uniform(-0.2, 0.2)
            kind = ("button", "marble", "flower")[(i + j) % 3]
            gift(f"shelf{j}_g{i}", kind, (x, 5.6, z + 0.3))
    box("photo_frame", (2.4, 0.15, 3.0), (4.5, 5.7, 4.2), mat("frame", hexc("#3a2a1a"), 0.6), 0.05)
    card("photo", 2.0, 2.6, (4.5, 5.6, 4.2), mat("photo_paper", hexc("#f2e2b8"), 0.8), "-Y")
    table((0, 1, 0))
    soup_bowl("table_bowl", (0, 1, 2.05))
    T = theo(t0, t1, "gasp")
    T.pose(t0, loc=(-3, -1, 0), rot=facing((-3, -1), (0, 5)))
    look_at(T, w(255), (0, 5, 4.0))
    B = bram(t0, t1, "smile")
    B.pose(t0, loc=(2.5, 0.5, 0), rot=facing((2.5, 0.5), (-3, -1)))
    cam = Cam()
    cam.key(t0, (-3, -5, 4.5), (0, 4, 3.5), lens=26, focus=9.0, fstop=4)
    cam.key(t1, (3, -4, 5.0), (0, 5, 4.0), lens=28, focus=9.0, fstop=4)
    cam.handheld(0.7)
    sfx(w(256), "gasp", 0.5)


@S(31, 268, 281, "He kept every single one. And on the wall, there was a photo.")
def s31(t0, t1):
    room(wall="#6a5a4a")
    rnd = random.Random(31)
    for j, z in enumerate((2.5, 4.0, 5.5)):
        box(f"shelf{j}", (10, 0.8, 0.25), (0, 5.6, z), mat(f"shelf{j}", hexc("#4a3423"), 0.7), 0.05)
        for i in range(9):
            x = -4.4 + i * 1.1 + rnd.uniform(-0.2, 0.2)
            kind = ("button", "marble", "flower")[(i + j) % 3]
            gift(f"shelf{j}_g{i}", kind, (x, 5.6, z + 0.3))
    box("photo_frame", (2.4, 0.15, 3.0), (4.5, 5.7, 4.2), mat("frame", hexc("#3a2a1a"), 0.6), 0.05)
    card("photo", 2.0, 2.6, (4.5, 5.6, 4.2), mat("photo_paper", hexc("#f2e2b8"), 0.8), "-Y")
    cam = Cam()
    cam.key(t0, (-2, -2, 3.0), (-4, 5.5, 2.8), lens=32, focus=8.0, fstop=3)
    cam.key(w(273), (2, -2, 4.0), (0, 5.5, 4.2), lens=32, focus=8.0, fstop=3)
    cam.key(w(277), (4.5, -1, 4.2), (4.5, 5.7, 4.2), lens=30, focus=6.0, fstop=3)
    cam.key(t1, (4.5, -0.5, 4.2), (4.5, 5.7, 4.2), lens=30, focus=6.0, fstop=3)
    cam.handheld(0.5)
    sfx(w(277), "sparkle", 0.6)


@S(32, 281, 291, "Mr. Bram, young, smiling, in front of a soup shop.")
def s32(t0, t1):
    world((0.9, 0.8, 0.6), 0.6)
    W.sun(3.5, rot=(45, 0, 30))
    room(wall="#c9a06a")
    box("counter", (6, 1.5, 2.2), (0, 3, 1.1), mat("counter", hexc("#8a5a32"), 0.6), 0.05)
    cyl("pot", 0.9, 1.0, (-1, 3, 2.7), mat("pot", hexc("#3a3a40"), 0.4, metal=0.6), 20)
    cyl("potsoup", 0.75, 0.1, (-1, 3, 3.2), mat("potsoup", hexc("#e8862e"), 0.3,
        emit=hexc("#e8862e"), estr=0.5), 20)
    card("sign", 3.5, 1.2, (0, 5.7, 5.0), mat("sign", hexc("#f2e2b8"), 0.8), "-Y")
    YB = young_bram(t0, t1, "happy")
    YB.pose(t0, loc=(0, 4.5, 0), rot=180)
    YB.act(t0 + 0.3, "wave", 0.8)
    for i, p in enumerate(((-2.5, 0.5, 0), (2.5, 0.5, 0))):
        k = townie(80 + i, t0, t1, "happy")
        k.pose(t0, loc=p, rot=facing(p, (0, 3)))
        soup_bowl(f"cust{i}", (p[0], p[1] - 1.2, 2.2))
    cam = Cam()
    cam.push(t0, t1, (0, 1.5, 4.6), 8.5, 6.5, yaw=0, pitch=4, lens=28, fstop=4)
    cam.handheld(0.6)
    sfx(w(284), "ding", 0.7)


@S(33, 291, 298, "He used to feed this whole town.")
def s33(t0, t1):
    world((0.9, 0.8, 0.6), 0.6)
    W.sun(3.5, rot=(45, 0, 30))
    room(wall="#c9a06a")
    box("counter", (6, 1.5, 2.2), (0, 3, 1.1), mat("counter", hexc("#8a5a32"), 0.6), 0.05)
    YB = young_bram(t0, t1, "happy")
    YB.pose(t0, loc=(0, 4.5, 0), rot=180)
    YB.act(t0, "hold", 1.0)
    for i, p in enumerate(((-3.5, 0.0, 0), (-1.2, -0.6, 0), (1.2, -0.6, 0), (3.5, 0.0, 0))):
        k = townie(90 + i, t0, t1, "happy")
        k.pose(t0, loc=p, rot=facing(p, (0, 3)))
        soup_bowl(f"serve{i}", (0, -1.2, 2.4), parent=k.root)
    cam = Cam()
    cam.orbit(t0, t1, (0, 2.5, 3.5), 9.0, -30, 25, pitch=8, lens=26, fstop=4)
    cam.handheld(0.7)
    sfx(t0 + 0.1, "chat", 0.5)
    sfx(w(295), "clink", 0.6)


@S(34, 298, 304, "And then his shop burned down.")
def s34(t0, t1):
    world((0.1, 0.08, 0.08), 0.4)
    room(wall="#3a3230", floor="#2a2422")
    box("counter", (6, 1.5, 2.2), (0, 3, 1.1), mat("counter_burnt", hexc("#1c1a18"), 0.9), 0.05)
    lt = light("fire", "POINT", (0, 3, 3.5), 0, (1.0, 0.45, 0.1), 1.0)
    tf = w(301)
    lt.data.energy = 0
    lt.data.keyframe_insert("energy", frame=F(t0))
    lt.data.energy = 5000
    lt.data.keyframe_insert("energy", frame=F(tf + 0.2))
    lt.data.energy = 2500
    lt.data.keyframe_insert("energy", frame=F(t1))
    smokes = []
    for i in range(5):
        sm = sphere(f"smoke{i}", 1.1, (-2 + i, 2.5 + (i % 2), 4.5 + (i % 3) * 0.8),
                    mat(f"smoke{i}", (0.15, 0.15, 0.15), 0.95), coll=None)
        sets.set_obj_visible(sm, t0, False)
        sets.set_obj_visible(sm, tf, True)
        smokes.append(sm)
    YB = young_bram(t0, t1, "worried")
    YB.pose(t0, loc=(-4, -2, 0), rot=facing((-4, -2), (0, 3)))
    YB.act(t0, "slump", 1.0)
    cam = Cam()
    cam.push(t0, t1, (0, 1, 4.5), 9.0, 6.5, yaw=0, pitch=6, lens=26, fstop=4)
    cam.handheld(1.8)
    sfx(tf, "whoosh", 0.7)


@S(35, 304, 314, "And everybody forgot him. Except me. I fed him back.")
def s35(t0, t1):
    street("dusk")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=False)
    B = bram(t0, t1, "neutral")
    cane(B)
    B.pose(t0, torso=(0, 12, 0), head=(0, 8, 0))
    B.walk(t0, w(308), (8, -30, 0), (20, -30, 0), rate=1.6, swing=18, arm=14)
    T = theo(t0, t1, "determined")
    carry = soup_bowl("carry", (0, -1.2, 2.4), parent=T.root)
    given = soup_bowl("given", (0, -1.2, 2.4), parent=B.root)
    sets.set_obj_visible(given, t0, False)
    tr = w(309)
    T.run(tr, w(311), (-8, -31, 0), (14, -31, 0), rate=3.4)
    look_at(B, tr, (0, -31, 4.0))
    tg = w(311)
    sets.set_obj_visible(carry, tg - 1.0 / 30, True)
    sets.set_obj_visible(carry, tg, False)
    sets.set_obj_visible(given, tg, True)
    T.pose(tg, armL=(60, 10), armR=(60, -10))
    B.face(w(312), "smile")
    T.face(w(312), "smile")
    cam = Cam()
    cam.key(t0, (8, -38, 5.0), (12, -30, 4.0), lens=26, focus=10.0, fstop=5)
    cam.key(tr, (2, -38, 5.0), (4, -30, 4.0), lens=26, focus=10.0, fstop=5)
    cam.key(tg, (14, -36, 4.5), (15, -30, 4.2), lens=30, focus=6.0, fstop=4)
    cam.key(t1, (14, -35, 4.5), (15, -30, 4.4), lens=30, focus=6.0, fstop=4)
    cam.handheld(0.8)
    sfx(tg, "place", 0.6)


# ================================================================== PAYOFF
@S(36, 314, 326, "The next night, it was not just my bowl on the step.")
def s36(t0, t1):
    street("night")
    cols = ["#f2c14e", "#6fb3e0", "#e2725b", "#8fd18c", "#9b8fd6", "#f59bb5", "#f0f0f0", "#e8d6a0"]
    for i, x in enumerate((-28, -18, -8, 2, 8, 16, 26, 34)):
        house(f"h{i}", (float(x), -26.0, 0.0), cols[i % len(cols)], "#4a5568", lit=True)
        soup_bowl(f"bowl{i}", (float(x), -29.6, 0.35))
    cam = Cam()
    cam.key(t0, (0, -70, 45), (0, -28, 0), lens=24, focus=50.0, fstop=11)
    cam.key(t1, (0, -58, 34), (0, -28, 0), lens=24, focus=42.0, fstop=11)
    cam.handheld(0.4)
    sfx(t0 + 0.2, "ding", 0.7)


@S(37, 326, 337, "It was every bowl, on every step, in the whole town.")
def s37(t0, t1):
    street("night")
    cols = ["#f2c14e", "#6fb3e0", "#e2725b", "#8fd18c"]
    houses = []
    for i, x in enumerate((-18, -8, 8, 18)):
        houses.append(house(f"h{i}", (float(x), -26.0, 0.0), cols[i], "#4a5568", lit=True))
    bowls = []
    for i, x in enumerate((-18, -8, 8, 18)):
        b = soup_bowl(f"bowl{i}", (float(x), -29.6, 0.35))
        sets.set_obj_visible(b, t0, False)
        bowls.append(b)
    for i, (x, tb) in enumerate(((-18, w(329)), (-8, w(331)), (8, w(334)), (18, w(335)))):
        k = townie(100 + i, t0, t1, "happy")
        k.walk(t0, tb, (x - 6, -33, 0), (x, -31.2, 0), rate=2.4)
        sets.set_obj_visible(bowls[i], tb, True)
        sfx(tb, "place", 0.5)
    cam = Cam()
    cam.push(t0, t1, (0, -31, 4.5), 14.0, 10.0, yaw=0, pitch=6, lens=24, fstop=8)
    cam.handheld(0.7)


@S(38, 337, 350, "And Mr. Bram did not eat alone anymore. He ate at our table.")
def s38(t0, t1):
    room(wall="#c98a6a")
    table((0, 2, 0))
    soup_bowl("bowl_bram", (-1.5, 2, 2.05))
    soup_bowl("bowl_theo", (1.5, 2, 2.05))
    soup_bowl("bowl_mum", (0, 0.6, 2.05))
    B = bram(t0, t1, "neutral")
    B.pose(t0, loc=(-1.5, 4.2, 0), rot=180, torso=(0, 18, 0), head=(0, 14, 0))
    B.pose(w(347), torso=(0, 0, 0), head=(0, -6, 0))
    B.face(w(347), "smile")
    T = theo(t0, t1, "happy")
    T.pose(t0, loc=(1.5, 4.2, 0), rot=180, torso=(0, 18, 0), head=(0, 14, 0))
    M = mum(t0, t1, "smile")
    M.pose(t0, loc=(0, -0.8, 0), rot=0, torso=(0, 18, 0), head=(0, 14, 0))
    cam = Cam()
    cam.push(t0, t1, (0, 2, 4.8), 8.5, 6.5, yaw=0, pitch=4, lens=28, fstop=4)
    cam.handheld(0.6)
    sfx(w(346), "clink", 0.5)


@S(39, 350, 368, "And he told us stories. And for the first time, the whole town unlocked their doors at six.")
def s39(t0, t1):
    street("dusk")
    H1 = house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    H2 = house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=True)
    open_door(H1["door_piv"], w(363), w(363) + 0.4)
    open_door(H2["door_piv"], w(363), w(363) + 0.4)
    B = bram(t0, t1, "happy")
    B.pose(t0, loc=(2, -32, 0), rot=0)
    B.act(w(352), "point", 1.0)
    B.act(w(354), "shrug", 1.0)
    lips(B, w(351), w(355))
    for i, p in enumerate(((-3, -29, 0), (-1, -35, 0), (5, -29.5, 0), (7, -35, 0), (0, -27.5, 0))):
        k = townie(110 + i, t0, t1, "happy")
        k.pose(t0, loc=p, rot=facing(p, (2, -32)))
        story.laugh(k, w(353), t1, flail=True)
    cam = Cam()
    cam.orbit(t0, t1, (2, -32, 4.2), 9.0, -40, 30, pitch=6, lens=26, fstop=4)
    cam.handheld(0.8)
    sfx(w(353), "kids_laugh", 0.7)
    sfx(w(363), "door", 0.6)


@S(40, 368, None, "In this town, everybody locked their door at six, except me. And tonight, nobody locked theirs.")
def s40(t0, t1):
    street("day")
    house("theo", THEO_HOUSE, "#f2c14e", "#a33b2f")
    house("bram", BRAM_HOUSE, "#5a5148", "#3a3230", lit=True)
    src = crowd_src("FIN", t0, t1, [130, 131, 132], mode="cheer", spread=4, seed=40)
    crowd(src, t0, t1, 10, ((-20, 20), (-40, -20)), (0, 0), (0, 0), seed=40)
    T = theo(t0, t1, "joy")
    T.pose(t0, loc=(-1.5, -31, 0), rot=0)
    T.act(t0, "cheer", 1.0)
    B = bram(t0, t1, "joy")
    B.pose(t0, loc=(1.5, -31, 0), rot=0)
    B.act(t0, "wave", 1.0)
    lips(T, t0, t1)
    confetti("cf", (0, -30, 10), (10, 8, 3), t0 + 0.05, 1.2, n=60)
    cam = Cam()
    cam.key(t0, (0, -45, 6), (0, -30, 4), lens=24, focus=16.0, fstop=8)
    cam.key(t1, (0, -55, 30), (0, -28, 2), lens=22, focus=30.0, fstop=11)
    cam.handheld(0.6)
    sfx(t0, "cheer", 1.0, dur=t1 - t0 + 1.2)
    sfx(t0 + 0.1, "confetti", 0.8)

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import os
import random
import time

WIN_W, WIN_H = 1000, 800   # the size everything on the hud is laid out for
view_w, view_h = WIN_W, WIN_H   # the size the window actually ended up
fovY = 70
TAU = math.pi * 2.0
FRAME_TIME = 1.0 / 60.0   # the game is held to 60 frames a second

# ------------------------------------------------------------------ world ---
WATER_Z = 0.0        # the surface of the swamp
PAD_Z = 6.0          # the pads float just above it
ARENA = 2600.0       # how far the water reaches before the bank starts

GRAVITY = -1500.0
JUMP_V = 1150.0      # the shove a lily pad gives you when you jump off it
LANDING_KEEP = 0.45  # how much of your speed survives coming down on a pad
PAD_MARGIN = 50.0    # how close to the rim the frog is allowed to walk

AIR_ACCEL = 1000.0   # how hard a held key pushes you through the air
MAX_SPEED = 560.0    # horizontal speed cap in the air
AIR_DRAG = 0.25      # per second, so you coast to a stop instead of stopping
MOUSE_SENS = 0.25    # degrees of turn per pixel of mouse
MOUSE_PITCH = 2.2    # how fast the mouse raises and lowers the camera

WALK_SPEED = 300.0   # you cannot sprint on land the way you fly through the air
WALK_ACCEL = 2000.0  # legs get up to speed quicker than a frog in mid air
GROUND_DRAG = 5.0    # friction, so a step is a step instead of a skate

# ------------------------------------------------------------------ flies ---
MAX_HP = 100
FLY_COUNT = 14
FLY_AGGRO_WOKEN = 1500.0   # once the serpent is loose, the swarm smells blood
FLY_SIZE = 46.0       # one square, nothing else
FLY_CORNER = 1550.0   # how far out from the middle the four clouds sit
FLY_SPREAD = 420.0    # how wide one cloud is
FLY_CLEAR = 950.0     # the middle of the swamp stays empty
FLY_AGGRO = 700.0     # a fly ignores the frog until it comes this close
FLY_SPEED = 250.0     # slower than a frog in flight, so you can always get away
FLY_IDLE_SPEED = 90.0 # how lazily it drifts around home when nobody is near
FLY_HIT_DIST = 80.0
FLY_DAMAGE = 2
FLY_COOLDOWN = 0.8    # seconds before the same fly can bite again
FLY_RECOIL = 90.0     # how far a fly bounces off after a bite
FLY_RESPAWN = 6.0     # a swatted fly is replaced by another one this long after

# ---------------------------------------------------------------- shooting --
START_AMMO = 50       # bullets, and the gun spends two of them a shot
SHOT_COST = 2
FIRE_COOLDOWN = 0.35
BULLET_SPEED = 1700.0
BULLET_LIFE = 1.1     # seconds before a bullet gives up
BULLET_SIZE = 13.0
BULLET_HIT = 46.0     # how close to a fly counts as a hit, measured flat

# ------------------------------------------------------------- the serpent --
SNAKE_HP = 500
SNAKE_SPEED = 165.0      # faster, but a frog in flight still leaves it behind
SNAKE_SEGMENTS = 11
SNAKE_SPACING = 32       # frames of trail between one segment and the next
SNAKE_HEAD = 150.0
SNAKE_SEG = 110.0
SNAKE_Z = 70.0           # it swims with its back out of the water
SNAKE_WEAVE = 150.0      # how wide it slithers side to side
SNAKE_KEEP = 110.0       # it comes right up to the frog now, close enough to bite
SNAKE_HIT = 95.0         # how close a bullet has to pass
SNAKE_REWARD = 50        # points for killing it
BULLET_DAMAGE = 10       # so fifty bullets, or twenty five shots, kill it

BITE_RANGE = 175.0       # head to frog, in three dimensions
BITE_DAMAGE = 50         # half the frog in one mouthful
BITE_COOLDOWN = 2.5      # it has to draw its head back before the next one

VENOM_EVERY = 2.2        # seconds between spits
VENOM_RANGE = 1900.0     # it only spits if the frog is this close
VENOM_SPEED = 430.0      # how fast the gob travels across the ground
VENOM_FALL = 220.0       # how hard the gob drops, which it is lobbed to allow for
VENOM_DAMAGE = 8
VENOM_HIT = 78.0
VENOM_LIFE = 9.0
VENOM_SIZE = 24.0

# ------------------------------------------------------------------- shop ---
# the shop is open anywhere on the island - set foot on his dirt and he trades
AMMO_PER_BUY = 5      # bullets a point buys
AMMO_PRICE = 1        # points they cost
SHIELD_MAX = 50       # a skin of glass that soaks damage before the frog does
SHIELD_PRICE = 50
CHEAT_POINTS = 100    # what the P cheat hands you

# ----------------------------------------------------------- the island -----
ISLAND_X, ISLAND_Y = 0.0, 1950.0
ISLAND_R = 560.0
ISLAND_Z = 62.0      # how far the island stands out of the water

# ------------------------------------------------- the black frog's island --
WIZ_X, WIZ_Y = -1750.0, 1000.0
WIZ_R = 370.0
WIZ_Z = 58.0
WIZ_YAW = math.degrees(math.atan2(WIZ_X, -WIZ_Y))   # he watches the open swamp
TREE_X, TREE_Y = WIZ_X + 110.0, WIZ_Y + 90.0

# the gate that shows up once the family is home. it does nothing yet.
GATE_X, GATE_Y = WIZ_X - 90.0, WIZ_Y + 230.0
GATE_W, GATE_H = 300.0, 320.0

HOUSE_X, HOUSE_Y = 0.0, 2010.0
HOUSE_W, HOUSE_D, HOUSE_H = 460.0, 360.0, 320.0
HOUSE_FRONT = HOUSE_Y - HOUSE_D / 2.0     # the wall facing the swamp
WALL_TOP = ISLAND_Z + HOUSE_H
WINDOW_W, WINDOW_H = 180.0, 180.0
WINDOW_X = HOUSE_X + 110.0
WINDOW_Z = ISLAND_Z + 215.0

# ---------------------------------------------------------------- colours ---
SKIN = (0.38, 0.66, 0.28)
SKIN_DARK = (0.26, 0.48, 0.19)
PALE_SKIN = (0.88, 0.90, 0.85)
PALE_DARK = (0.68, 0.72, 0.68)
WIZ_SKIN = (0.17, 0.17, 0.21)
WIZ_DARK = (0.10, 0.10, 0.13)
WIZ_HAT = (0.24, 0.16, 0.40)
WIZ_BRIM = (0.16, 0.10, 0.28)
WIFE_SKIN = (0.47, 0.71, 0.41)
CHILD_SKIN = (0.60, 0.82, 0.47)
TRUNK = (0.34, 0.24, 0.16)
LEAF = (0.19, 0.43, 0.21)
GATE_STONE = (0.34, 0.34, 0.40)
GATE_MOUTH = (0.07, 0.05, 0.12)
SHIELD_BLUE = (0.45, 0.78, 0.95)
EYE_WHITE = (0.96, 0.96, 0.90)
BLACK = (0.06, 0.06, 0.07)
LINE_DARK = (0.10, 0.20, 0.08)
GUN_STEEL = (0.30, 0.32, 0.37)
FLY_BODY = (0.14, 0.13, 0.16)
FLY_ANGRY = (0.42, 0.13, 0.14)   # what it turns while it is coming for you
BULLET = (1.0, 0.88, 0.42)
SNAKE_DARK = (0.15, 0.33, 0.19)
SNAKE_MID = (0.24, 0.47, 0.26)
SNAKE_EYE = (0.96, 0.84, 0.24)
SNAKE_TONGUE = (0.85, 0.25, 0.35)
VENOM = (0.56, 0.92, 0.30)

PAD_GREEN = (0.24, 0.58, 0.26)
PAD_EDGE = (0.36, 0.78, 0.36)
PAD_VEIN = (0.15, 0.40, 0.17)
WATER_A = (0.09, 0.20, 0.30)
WATER_B = (0.07, 0.16, 0.25)

BANK_A = (0.24, 0.22, 0.20)
BANK_B = (0.19, 0.18, 0.17)
GRASS = (0.30, 0.44, 0.22)
DIRT = (0.33, 0.26, 0.17)

HOUSE_WALL = (0.54, 0.42, 0.29)
HOUSE_TRIM = (0.36, 0.27, 0.18)
WINDOW_DARK = (0.09, 0.09, 0.12)
PANEL = (0.07, 0.10, 0.09)
PANEL_EDGE = (0.36, 0.62, 0.34)

# brightness per face: top, bottom, front, back, right, left
FACE_SHADE = (
    (1.00, (0, 0, 1)),
    (0.42, (0, 0, -1)),
    (0.90, (0, 1, 0)),
    (0.54, (0, -1, 0)),
    (0.74, (1, 0, 0)),
    (0.61, (-1, 0, 0)),
)


# ================================================================ drawing ====

def box(size_x, size_y, size_z, color):
    x, y, z = size_x / 2.0, size_y / 2.0, size_z / 2.0
    red, green, blue = color

    corners = {
        (0, 0, 1): ((-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)),
        (0, 0, -1): ((-x, -y, -z), (-x, y, -z), (x, y, -z), (x, -y, -z)),
        (0, 1, 0): ((-x, y, -z), (-x, y, z), (x, y, z), (x, y, -z)),
        (0, -1, 0): ((-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)),
        (1, 0, 0): ((x, -y, -z), (x, y, -z), (x, y, z), (x, -y, z)),
        (-1, 0, 0): ((-x, -y, -z), (-x, -y, z), (-x, y, z), (-x, y, -z)),
    }

    glBegin(GL_QUADS)
    for shade, face in FACE_SHADE:
        glColor3f(red * shade, green * shade, blue * shade)
        for vertex in corners[face]:
            glVertex3f(*vertex)
    glEnd()


def span(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
                     + (a[2] - b[2]) ** 2)


def part(color, position, size):
    glPushMatrix()
    glTranslatef(*position)
    box(size[0], size[1], size[2], color)
    glPopMatrix()


def line(start, end, color):
    glColor3f(*color)
    glBegin(GL_LINES)
    glVertex3f(*start)
    glVertex3f(*end)
    glEnd()


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18, color=(1, 1, 1)):
    glColor3f(*color)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


# The flat overlay is stacked in z, and the order matters. gluOrtho2D leaves a
# depth range of -1 to 1 where a HIGHER z is nearer the eye, and the depth test
# is GL_LESS - so anything drawn at the same z as what is already there gets
# thrown away. Panels sit behind, their borders further back still, and
# glRasterPos2f puts text at z = 0, in front of everything.
PANEL_FILL_Z = -0.2


def draw_panel(left, bottom, width, height, color, edge=None,
               depth=PANEL_FILL_Z):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    if edge:
        behind = depth - 0.2
        glColor3f(*edge)
        glBegin(GL_QUADS)
        glVertex3f(left - 3, bottom - 3, behind)
        glVertex3f(left + width + 3, bottom - 3, behind)
        glVertex3f(left + width + 3, bottom + height + 3, behind)
        glVertex3f(left - 3, bottom + height + 3, behind)
        glEnd()

    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex3f(left, bottom, depth)
    glVertex3f(left + width, bottom, depth)
    glVertex3f(left + width, bottom + height, depth)
    glVertex3f(left, bottom + height, depth)
    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def disc(cx, cy, z, radius, color, segs=20):
    glColor3f(*color)
    glBegin(GL_QUADS)
    for i in range(segs):
        a0 = TAU * i / segs
        a1 = TAU * (i + 1) / segs
        glVertex3f(cx, cy, z)
        glVertex3f(cx + math.cos(a0) * radius, cy + math.sin(a0) * radius, z)
        glVertex3f(cx + math.cos(a1) * radius, cy + math.sin(a1) * radius, z)
        glVertex3f(cx, cy, z)
    glEnd()


# =============================================================== the frogs ===
# Drawn facing +y. Sizes are (width, depth, height).

FACE_W, FACE_D, FACE_H = 130.0, 100.0, 80.0
FACE_Z = 112.0                       # how high the face floats above its feet
FACE_FRONT = FACE_D / 2.0            # the cheek the mouth and nose sit on
FACE_SIDE = FACE_W / 2.0             # where the arms hang from
FROG_LOW = FACE_Z - 45.0             # lowest bit of the frog: the fingertips


def draw_face(skin=SKIN):
    part(skin, (0, 0, FACE_Z), (FACE_W, FACE_D, FACE_H))

    # mouth: a line drawn just off the cheek, three of them stacked so it is
    # thick enough to see from a distance
    for i in range(3):
        z = FACE_Z - 26 + i
        line((-46, FACE_FRONT + 1, z), (46, FACE_FRONT + 1, z), LINE_DARK)

    # nostrils
    part(BLACK, (-16, FACE_FRONT + 1, FACE_Z + 8), (10, 6, 8))
    part(BLACK, (16, FACE_FRONT + 1, FACE_Z + 8), (10, 6, 8))

    # eyes, squares sitting on top of the head
    for side in (-1, 1):
        x = side * 38
        part(EYE_WHITE, (x, 5, FACE_Z + 54), (36, 36, 36))
        part(BLACK, (x, 24, FACE_Z + 56), (16, 6, 20))


def draw_arms(dark=SKIN_DARK):
    for side in (-1, 1):
        x = side * (FACE_SIDE + 9)
        part(dark, (x, 10, FACE_Z - 6), (22, 22, 54))     # arm
        part(dark, (x, 24, FACE_Z - 38), (26, 32, 12))    # hand
        # fingers
        for i in (-1, 0, 1):
            line((x + i * 8, 12, FACE_Z - 43), (x + i * 8, 42, FACE_Z - 45),
                 LINE_DARK)


GUN_PIVOT_Y = FACE_FRONT - 8.0   # roughly where the barrels leave the mouth
GUN_MOUTH_Z = FACE_Z - 26.0
BARREL_LENGTH = 100.0
BARREL_X = 9.0


def draw_gun():
    for side in (-1, 1):
        # they start a little inside the mouth so there is no gap at the lips
        part(GUN_STEEL, (side * BARREL_X, GUN_PIVOT_Y + 50.0, GUN_MOUTH_Z),
             (17, BARREL_LENGTH, 14))


def draw_frog():
    glPushMatrix()
    # frog_pos is where the frog's feet are, so the model is dropped by the
    # height of its lowest part
    glTranslatef(frog_pos[0], frog_pos[1], frog_pos[2] - FROG_LOW)
    glRotatef(frog_yaw, 0, 0, 1)

    draw_arms()
    draw_face()
    draw_gun()
    glPopMatrix()


_QUADRIC = None


def quadric():
    global _QUADRIC
    if _QUADRIC is None:
        _QUADRIC = gluNewQuadric()
    return _QUADRIC


def draw_wizard_hat():
    part(WIZ_BRIM, (0, 4, FACE_Z + 78), (172, 152, 12))
    glPushMatrix()
    glTranslatef(0, 4, FACE_Z + 84)
    glColor3f(*WIZ_HAT)
    gluCylinder(quadric(), 76, 0, 170, 14, 1)      # base radius, tip, height
    glPopMatrix()


def draw_wizard():
    if not wizard_here:
        return

    glPushMatrix()
    glTranslatef(WIZ_X - 90.0, WIZ_Y - 60.0, WIZ_Z - FROG_LOW)
    glRotatef(WIZ_YAW, 0, 0, 1)
    draw_arms(WIZ_DARK)
    draw_face(WIZ_SKIN)
    draw_wizard_hat()
    glPopMatrix()


def draw_family():
    if not family_home:
        return

    people = ((TREE_X - 250.0, TREE_Y - 120.0, 0.82, WIFE_SKIN, SKIN_DARK),
              (TREE_X - 150.0, TREE_Y - 200.0, 0.42, CHILD_SKIN, SKIN_DARK),
              (TREE_X - 340.0, TREE_Y - 220.0, 0.42, CHILD_SKIN, SKIN_DARK))

    for x, y, scale, skin, dark in people:
        glPushMatrix()
        glTranslatef(x, y, WIZ_Z)
        glRotatef(WIZ_YAW, 0, 0, 1)
        glScalef(scale, scale, scale)
        glTranslatef(0, 0, -FROG_LOW)
        draw_arms(dark)
        draw_face(skin)
        glPopMatrix()


def draw_gate():
    if not family_home:
        return

    half = GATE_W / 2.0
    for side in (-1, 1):
        part(GATE_STONE, (GATE_X + side * half, GATE_Y, WIZ_Z + GATE_H / 2.0),
             (52, 56, GATE_H))
    part(GATE_STONE, (GATE_X, GATE_Y, WIZ_Z + GATE_H + 26.0),
         (GATE_W + 104.0, 62, 52))
    # whatever is between the posts is not the island behind it
    part(GATE_MOUTH, (GATE_X, GATE_Y, WIZ_Z + GATE_H / 2.0),
         (GATE_W - 40.0, 14, GATE_H - 30.0))


def draw_tree():
    part(TRUNK, (TREE_X, TREE_Y, WIZ_Z + 120.0), (48, 48, 240))
    part(LEAF, (TREE_X, TREE_Y, WIZ_Z + 350.0), (250, 250, 250))


def draw_wizard_island():
    glColor3f(*DIRT)
    glBegin(GL_QUADS)
    segs = 18
    for i in range(segs):
        a0 = TAU * i / segs
        a1 = TAU * (i + 1) / segs
        x0 = WIZ_X + math.cos(a0) * WIZ_R
        y0 = WIZ_Y + math.sin(a0) * WIZ_R
        x1 = WIZ_X + math.cos(a1) * WIZ_R
        y1 = WIZ_Y + math.sin(a1) * WIZ_R
        glVertex3f(x0, y0, WATER_Z - 30.0)
        glVertex3f(x1, y1, WATER_Z - 30.0)
        glVertex3f(x1, y1, WIZ_Z)
        glVertex3f(x0, y0, WIZ_Z)
    glEnd()

    disc(WIZ_X, WIZ_Y, WIZ_Z, WIZ_R, GRASS, segs=18)
    draw_tree()
    draw_gate()


def draw_window_frog():
    glPushMatrix()
    glTranslatef(WINDOW_X, HOUSE_FRONT - 16.0, WINDOW_Z)
    glRotatef(180, 0, 0, 1)          # turn around to look out of the window
    glScalef(0.55, 0.55, 0.55)
    glTranslatef(0, 0, -FACE_Z)      # drop the face to the middle of the hole

    draw_arms(PALE_DARK)
    draw_face(PALE_SKIN)
    glPopMatrix()


# ============================================================ the lilypads ===

PAD_NOTCH = 30.0   # degrees of the wedge cut out of the rim
PAD_SEGS = 16      # line segments around the rim
PAD_VEINS = 8


def build_pads():
    pads = [(0.0, 0.0, 200.0)]
    rings = ((640.0, 6), (1250.0, 8), (1850.0, 10), (2340.0, 12))

    for ring, (radius, count) in enumerate(rings):
        for i in range(count):
            angle = TAU * i / count + ring * 0.42
            wobble = math.sin(i * 2.3 + ring * 1.7)
            r = radius + wobble * 80.0
            x = math.cos(angle) * r
            y = math.sin(angle) * r
            size = 155.0 + wobble * 22.0
            if math.hypot(x - ISLAND_X, y - ISLAND_Y) < ISLAND_R + size + 90.0:
                continue
            if math.hypot(x - WIZ_X, y - WIZ_Y) < WIZ_R + size + 90.0:
                continue
            pads.append((x, y, size))

    return tuple(pads)


PADS = build_pads()


def pad_rim(cx, cy, radius, t, z):
    a = math.radians(90.0 + PAD_NOTCH / 2.0 + (360.0 - PAD_NOTCH) * t)
    return (cx + math.cos(a) * radius, cy + math.sin(a) * radius, z)


def draw_lilypads():
    # the leaves: a fan of quads from the middle out to the rim
    glColor3f(*PAD_GREEN)
    glBegin(GL_QUADS)
    for cx, cy, radius in PADS:
        for i in range(PAD_SEGS):
            ax, ay, az = pad_rim(cx, cy, radius, i / float(PAD_SEGS), PAD_Z)
            bx, by, bz = pad_rim(cx, cy, radius, (i + 1) / float(PAD_SEGS), PAD_Z)
            glVertex3f(cx, cy, PAD_Z)
            glVertex3f(ax, ay, az)
            glVertex3f(bx, by, bz)
            glVertex3f(cx, cy, PAD_Z)
    glEnd()

    # the rims and the veins, a hair above the leaf so they do not fight it
    top = PAD_Z + 1.0
    glBegin(GL_LINES)
    for cx, cy, radius in PADS:
        glColor3f(*PAD_EDGE)
        previous = pad_rim(cx, cy, radius, 0.0, top)
        for i in range(1, PAD_SEGS + 1):
            current = pad_rim(cx, cy, radius, i / float(PAD_SEGS), top)
            glVertex3f(*previous)
            glVertex3f(*current)
            previous = current

        # the two straight edges of the wedge, back to the middle
        glVertex3f(cx, cy, top)
        glVertex3f(*pad_rim(cx, cy, radius, 0.0, top))
        glVertex3f(cx, cy, top)
        glVertex3f(*pad_rim(cx, cy, radius, 1.0, top))

        glColor3f(*PAD_VEIN)
        for i in range(1, PAD_VEINS):
            glVertex3f(cx, cy, top)
            glVertex3f(*pad_rim(cx, cy, radius, i / float(PAD_VEINS), top))
    glEnd()


# ================================================================= flies =====

def build_flies():
    random.seed(11)
    corners = ((-1, -1), (-1, 1), (1, -1), (1, 1))
    swarm = []
    picked = 0

    while len(swarm) < FLY_COUNT:
        side_x, side_y = corners[picked % 4]
        picked += 1
        x = side_x * FLY_CORNER + random.uniform(-FLY_SPREAD, FLY_SPREAD)
        y = side_y * FLY_CORNER + random.uniform(-FLY_SPREAD, FLY_SPREAD)

        if math.hypot(x, y) < FLY_CLEAR:
            continue
        if math.hypot(x - ISLAND_X, y - ISLAND_Y) < ISLAND_R + 250.0:
            continue
        if math.hypot(x - WIZ_X, y - WIZ_Y) < WIZ_R + 250.0:
            continue

        swarm.append({
            "x": x, "y": y, "z": random.uniform(160.0, 380.0),
            "home": (x, y, random.uniform(160.0, 380.0)),
            "orbit": random.uniform(70.0, 170.0),
            "phase": random.uniform(0.0, TAU),
            "speed": random.uniform(0.5, 1.1),
            "cool": 0.0,
            "angry": False,
            "alive": True,
            "respawn": 0.0,
        })
    return swarm


flies = build_flies()


def update_flies(dt, now):

    # the middle of the frog, not its feet: flies aim for the face
    target = (frog_pos[0], frog_pos[1], frog_pos[2] + 45.0)

    for fly in flies:
        # a swatted one is gone for a while, then another takes its place back
        # out at the cloud it came from
        if not fly["alive"]:
            fly["respawn"] -= dt
            if fly["respawn"] <= 0.0:
                fly["x"], fly["y"], fly["z"] = fly["home"]
                fly["alive"] = True
                fly["cool"] = 0.0
            continue

        fly["cool"] = max(0.0, fly["cool"] - dt)

        dx = target[0] - fly["x"]
        dy = target[1] - fly["y"]
        dz = target[2] - fly["z"]
        distance = math.sqrt(dx * dx + dy * dy + dz * dz)

        fly["angry"] = distance < fly_aggro and not dead

        if fly["angry"]:
            # bite if it has reached the frog and is off cooldown
            if distance < FLY_HIT_DIST:
                if fly["cool"] <= 0.0:
                    take_damage(FLY_DAMAGE, "THE FLIES GOT HIM")
                    fly["cool"] = FLY_COOLDOWN
                    if distance > 1e-6:
                        # shove it back out so it has to come round again
                        fly["x"] -= dx / distance * FLY_RECOIL
                        fly["y"] -= dy / distance * FLY_RECOIL
                        fly["z"] -= dz / distance * FLY_RECOIL
                continue

            step = FLY_SPEED * dt / distance
            fly["x"] += dx * step
            fly["y"] += dy * step
            fly["z"] += dz * step
            continue

        # nobody around: drift back towards a slow circle over home
        hx, hy, hz = fly["home"]
        angle = now * fly["speed"] + fly["phase"]
        want_x = hx + math.cos(angle) * fly["orbit"]
        want_y = hy + math.sin(angle) * fly["orbit"]
        want_z = hz + math.sin(angle * 1.7) * 40.0

        to_x, to_y, to_z = want_x - fly["x"], want_y - fly["y"], want_z - fly["z"]
        length = math.sqrt(to_x * to_x + to_y * to_y + to_z * to_z)
        if length > 1e-6:
            step = min(1.0, FLY_IDLE_SPEED * dt / length)
            fly["x"] += to_x * step
            fly["y"] += to_y * step
            fly["z"] += to_z * step


def draw_flies():
    for fly in flies:
        if fly["alive"]:
            part(FLY_ANGRY if fly["angry"] else FLY_BODY,
                 (fly["x"], fly["y"], fly["z"]), (FLY_SIZE, FLY_SIZE, FLY_SIZE))


# ============================================================== the serpent ==

snake = {}
venom = []


def reset_snake(alive=False):
    snake.clear()
    snake.update({
        "x": 0.0, "y": -2200.0, "z": SNAKE_Z,
        "hp": SNAKE_HP,
        "alive": alive,
        "yaw": 0.0,
        "trail": [(0.0, -2200.0)],
        "spit": VENOM_EVERY,
        "bite": BITE_COOLDOWN,
    })
    venom.clear()


reset_snake(alive=False)


def snake_parts():
    parts = [(snake["x"], snake["y"], snake["z"], SNAKE_HEAD)]
    trail = snake["trail"]
    for i in range(1, SNAKE_SEGMENTS):
        step = i * SNAKE_SPACING
        if step >= len(trail):
            break
        x, y = trail[-step]
        parts.append((x, y, snake["z"], SNAKE_SEG - i * 5.0))
    return parts


def spit_venom():
    mouth_z = snake["z"] + 60.0
    dx = frog_pos[0] - snake["x"]
    dy = frog_pos[1] - snake["y"]
    dz = (frog_pos[2] + 45.0) - mouth_z

    flat = math.hypot(dx, dy)
    if flat < 1e-6:
        return

    airtime = flat / VENOM_SPEED
    venom.append({"x": snake["x"], "y": snake["y"], "z": mouth_z,
                  "vx": dx / airtime,
                  "vy": dy / airtime,
                  "vz": dz / airtime + 0.5 * VENOM_FALL * airtime,
                  "life": VENOM_LIFE})


def update_snake(dt, now):

    if snake["alive"]:
        dx = frog_pos[0] - snake["x"]
        dy = frog_pos[1] - snake["y"]
        distance = math.hypot(dx, dy)

        if distance > 1e-6:
            forward_x, forward_y = dx / distance, dy / distance
        else:
            forward_x, forward_y = 0.0, 1.0

        if distance > SNAKE_KEEP:
            # closing in, with a sideways wobble on top so it slithers
            weave = math.sin(now * 1.3) * SNAKE_WEAVE
            move_x = forward_x * SNAKE_SPEED - forward_y * weave
            move_y = forward_y * SNAKE_SPEED + forward_x * weave
        else:
            # near enough: circle the frog rather than stopping. a serpent that
            # halts piles its whole body up on its own head
            move_x = -forward_y * SNAKE_SPEED
            move_y = forward_x * SNAKE_SPEED

        snake["x"] += move_x * dt
        snake["y"] += move_y * dt
        snake["yaw"] = math.degrees(math.atan2(-move_x, move_y))

        snake["trail"].append((snake["x"], snake["y"]))
        if len(snake["trail"]) > SNAKE_SEGMENTS * SNAKE_SPACING + 4:
            del snake["trail"][0]

        snake["spit"] -= dt
        if snake["spit"] <= 0.0 and distance < VENOM_RANGE and not dead:
            spit_venom()
            snake["spit"] = VENOM_EVERY

        # the bite: measured in three dimensions from the head, so hanging in
        # the air above it is a way out
        snake["bite"] -= dt
        head = (snake["x"], snake["y"], snake["z"] + 30.0)
        body = (frog_pos[0], frog_pos[1], frog_pos[2] + 45.0)
        if snake["bite"] <= 0.0 and not dead and span(head, body) < BITE_RANGE:
            take_damage(BITE_DAMAGE, "THE SERPENT ATE HIM")
            snake["bite"] = BITE_COOLDOWN
            announce("THE SERPENT BIT HIM   -%d" % BITE_DAMAGE, 1.6)

    # the venom keeps flying whether the serpent lives or not
    body = (frog_pos[0], frog_pos[1], frog_pos[2] + 45.0)
    for gob in venom:
        gob["x"] += gob["vx"] * dt
        gob["vz"] -= VENOM_FALL * dt     # it arcs over on the way
        gob["y"] += gob["vy"] * dt
        gob["z"] += gob["vz"] * dt
        gob["life"] -= dt

        if gob["z"] < WATER_Z:
            gob["life"] = 0.0
            continue

        if not dead and span(body, (gob["x"], gob["y"], gob["z"])) < VENOM_HIT:
            take_damage(VENOM_DAMAGE, "THE SERPENT'S VENOM GOT HIM")
            gob["life"] = 0.0

    venom[:] = [gob for gob in venom if gob["life"] > 0.0]


def hurt_snake(damage):
    global points, family_home, fly_aggro

    if not snake["alive"]:
        return False

    snake["hp"] -= damage
    if snake["hp"] <= 0:
        snake["hp"] = 0
        snake["alive"] = False
        points += SNAKE_REWARD
        family_home = True      # whatever it stole comes back under the tree
        # with the thing in the reeds dead, nothing in the swamp wants a fight
        fly_aggro = 0.0
        return True
    return False


def draw_snake():
    if not snake["alive"]:
        return

    parts = snake_parts()

    # body first, tail to neck, so the head sits on top of the pile
    for i in range(len(parts) - 1, 0, -1):
        x, y, z, size = parts[i]
        part(SNAKE_DARK if i % 2 else SNAKE_MID, (x, y, z), (size, size, size))

    # head, turned to face the way it is going
    glPushMatrix()
    glTranslatef(snake["x"], snake["y"], snake["z"])
    glRotatef(snake["yaw"], 0, 0, 1)

    box(SNAKE_HEAD, SNAKE_HEAD + 34.0, SNAKE_HEAD - 34.0, SNAKE_MID)
    part(SNAKE_EYE, (-44, 56, 44), (30, 24, 22))
    part(SNAKE_EYE, (44, 56, 44), (30, 24, 22))
    part(BLACK, (-44, 68, 44), (14, 8, 18))               # slit pupils
    part(BLACK, (44, 68, 44), (14, 8, 18))
    part(SNAKE_DARK, (0, 68, -32), (96, 48, 20))          # jaw

    # forked tongue: two lines flicking out of the mouth
    flick = 44.0 + 26.0 * math.sin(game_time * 7.0)
    for side in (-1, 1):
        line((0, 94, -18), (side * 24, 94 + flick, -10), SNAKE_TONGUE)
    glPopMatrix()


def draw_venom():
    for gob in venom:
        part(VENOM, (gob["x"], gob["y"], gob["z"]),
             (VENOM_SIZE, VENOM_SIZE, VENOM_SIZE))


# ================================================================ the swamp ==

def draw_water():
    cells = 14
    step = 2.0 * ARENA / cells
    glBegin(GL_QUADS)
    for row in range(cells):
        for col in range(cells):
            glColor3f(*(WATER_A if (row + col) % 2 == 0 else WATER_B))
            x0 = -ARENA + col * step
            y0 = -ARENA + row * step
            glVertex3f(x0, y0, WATER_Z)
            glVertex3f(x0 + step, y0, WATER_Z)
            glVertex3f(x0 + step, y0 + step, WATER_Z)
            glVertex3f(x0, y0 + step, WATER_Z)
    glEnd()


BANK_D = 260.0     # how thick the bank is
BANK_STEP = 520.0  # how long one block of it is


def draw_border():
    edge = ARENA + BANK_D / 2.0
    count = int(2.0 * ARENA / BANK_STEP)

    for i in range(count):
        t = -ARENA + BANK_STEP * (i + 0.5)
        height = 150.0 + 45.0 * math.sin(i * 1.7)
        color = BANK_A if i % 2 == 0 else BANK_B
        z = WATER_Z + height / 2.0 - 20.0
        length = BANK_STEP + 16.0
        part(color, (t, -edge, z), (length, BANK_D, height))
        part(color, (t, edge, z), (length, BANK_D, height))
        part(color, (-edge, t, z), (BANK_D, length, height))
        part(color, (edge, t, z), (BANK_D, length, height))

    # the four corners, which the runs along the sides do not cover
    for sx in (-1, 1):
        for sy in (-1, 1):
            part(BANK_A, (sx * edge, sy * edge, WATER_Z + 65.0),
                 (BANK_D, BANK_D, 170.0))


def draw_island():
    # the dirt sides, a ring of quads from under the water up to the grass
    glColor3f(*DIRT)
    glBegin(GL_QUADS)
    segs = 20
    for i in range(segs):
        a0 = TAU * i / segs
        a1 = TAU * (i + 1) / segs
        x0 = ISLAND_X + math.cos(a0) * ISLAND_R
        y0 = ISLAND_Y + math.sin(a0) * ISLAND_R
        x1 = ISLAND_X + math.cos(a1) * ISLAND_R
        y1 = ISLAND_Y + math.sin(a1) * ISLAND_R
        glVertex3f(x0, y0, WATER_Z - 30.0)
        glVertex3f(x1, y1, WATER_Z - 30.0)
        glVertex3f(x1, y1, ISLAND_Z)
        glVertex3f(x0, y0, ISLAND_Z)
    glEnd()

    disc(ISLAND_X, ISLAND_Y, ISLAND_Z, ISLAND_R, GRASS)


def draw_house():
    part(HOUSE_WALL, (HOUSE_X, HOUSE_Y, ISLAND_Z + HOUSE_H / 2.0),
         (HOUSE_W, HOUSE_D, HOUSE_H))

    # chimney, standing on the wall top now that there is nothing over it
    part(HOUSE_TRIM, (HOUSE_X + 150.0, HOUSE_Y + 70.0, WALL_TOP + 90.0),
         (70.0, 70.0, 180.0))

    # window: a frame with a dark hole cut into it
    part(HOUSE_TRIM, (WINDOW_X, HOUSE_FRONT - 3.0, WINDOW_Z),
         (WINDOW_W + 26.0, 12.0, WINDOW_H + 26.0))
    part(WINDOW_DARK, (WINDOW_X, HOUSE_FRONT - 8.0, WINDOW_Z),
         (WINDOW_W, 12.0, WINDOW_H))


# ================================================================ the game ===

frog_pos = [0.0, 0.0, PAD_Z]
frog_vel = [0.0, 0.0, 0.0]
frog_yaw = 0.0
grounded = True      # standing on something instead of flying over the swamp
standing_on = PADS[0]   # the pad under the frog's feet, or None for solid ground
ground_z = PAD_Z     # the height of whatever it is standing on
hp = MAX_HP
ammo = START_AMMO
points = 0           # one for every fly swatted, spend it on something later
bullets = []
fire_timer = 0.0
shop_note = ""       # what the white frog said last
shop_note_timer = 0.0
banner = ""          # a big line across the middle, for big moments
banner_timer = 0.0

wizard_here = True   # the black frog, until he wakes the serpent and is gone
talk_line = -1       # which line of his he is saying, -1 for not talking yet
family_line = -1     # and the same for the wife, once she is home
family_home = False  # wife and two little ones, back once the serpent is dead
fly_aggro = FLY_AGGRO
shield = 0           # soaks damage before the frog's own health does
first_person = False # down at the frog's eye level, looking along the barrels

screen = "title"     # title, cheats, or playing
menu_index = 0
menu_note = ""       # what the menu last said back to you

MENU = ("PLAY", "PLAY AGAIN", "NEXT LEVEL", "CHEAT KEYS", "EXIT")

STORY = (
    "A frog came home to an empty pond.",
    "",
    "The reeds were trodden flat, the door of his house stood open,",
    "and his wife and his two children were not in it.",
    "",
    "So he dug his father's gun out of the mud, put it in his mouth",
    "the way his father had, and went out over the lily pads to ask",
    "the swamp what it had done with them.",
)

CHEAT_KEYS = (
    ("K", "the serpent drops dead where it swims"),
    ("P", "+100 points, straight into the purse"),
    ("F", "first person, down at the frog's eye"),
    ("M", "take or release the mouse for aiming"),
    ("R", "restart the round"),
    ("ESC", "back to this menu"),
)

WIZARD_WORDS = (
    '"You smell of gunpowder and pond water, little one."',
    '"Something long took your family. I watched it go."',
    '"It sleeps in the southern reeds, coiled around what it stole."',
    '"I can wake it for you. I cannot put it back to sleep."',
    '"Say the word, and the reeds will open."',
)

FAMILY_WORDS = (
    '"You came back. The little ones never stopped watching the water."',
    '"It was never the serpent, love. The serpent was only the lock."',
    '"The black frog put us behind it. He has done it to others since."',
    '"Nine from the east marsh. Eleven from the reeds past the bank."',
    '"He is gathering children for something, and his gate is already open."',
)
dead = False
death_text = ""      # what finished him off
keys_down = set()    # every movement key being held right now
game_time = 0.0      # seconds since the game started, for the swarm

cam_offset = 0.0     # extra angle the arrow keys peek around with
cam_height = 300.0
cam_radius = 620.0
cam_look = [0.0, 0.0, 0.0]
mouse_look = False   # off until you click: the cursor is yours to start with

last_clock = time.perf_counter()
next_frame = last_clock   # when the next frame is due


def heading():
    r = math.radians(frog_yaw)
    return (-math.sin(r), math.cos(r))


def sideways():
    r = math.radians(frog_yaw)
    return (math.cos(r), math.sin(r))


def muzzle(side):
    right_x, right_y = sideways()
    forward_x, forward_y = heading()
    along = GUN_PIVOT_Y + BARREL_LENGTH
    across = side * BARREL_X

    return (frog_pos[0] + right_x * across + forward_x * along,
            frog_pos[1] + right_y * across + forward_y * along,
            frog_pos[2] - FROG_LOW + GUN_MOUTH_Z)


def shoot():
    global ammo, fire_timer

    if dead or fire_timer > 0.0 or ammo < SHOT_COST:
        return

    forward_x, forward_y = heading()
    for side in (-1, 1):
        x, y, z = muzzle(side)
        bullets.append({"x": x, "y": y, "z": z,
                        "vx": forward_x * BULLET_SPEED,
                        "vy": forward_y * BULLET_SPEED,
                        "life": BULLET_LIFE})

    ammo -= SHOT_COST
    fire_timer = FIRE_COOLDOWN


def update_bullets(dt):
    global points, fire_timer

    fire_timer = max(0.0, fire_timer - dt)

    for bullet in bullets:
        bullet["x"] += bullet["vx"] * dt
        bullet["y"] += bullet["vy"] * dt
        bullet["life"] -= dt

        if abs(bullet["x"]) > ARENA + 200.0 or abs(bullet["y"]) > ARENA + 200.0:
            bullet["life"] = 0.0
            continue

        hit_something = False

        # the serpent is a wall of body segments, and every one of them counts
        if snake["alive"]:
            for sx, sy, _sz, size in snake_parts():
                if math.hypot(bullet["x"] - sx,
                              bullet["y"] - sy) < SNAKE_HIT + size * 0.2:
                    if hurt_snake(BULLET_DAMAGE):
                        announce("THE SERPENT IS DEAD.  THEY ARE COMING HOME.",
                                 6.0)
                    bullet["life"] = 0.0
                    hit_something = True
                    break
        if hit_something:
            continue

        for fly in flies:
            if not fly["alive"]:
                continue
            # flat aiming: only the bearing counts, so a fly hanging high over
            # the line of fire is just as dead as one at barrel height
            if math.hypot(bullet["x"] - fly["x"],
                          bullet["y"] - fly["y"]) < BULLET_HIT:
                fly["alive"] = False
                fly["respawn"] = FLY_RESPAWN
                fly["angry"] = False
                points += 1
                bullet["life"] = 0.0
                break

    bullets[:] = [b for b in bullets if b["life"] > 0.0]


def draw_bullets():
    for bullet in bullets:
        part(BULLET, (bullet["x"], bullet["y"], bullet["z"]),
             (BULLET_SIZE, BULLET_SIZE, BULLET_SIZE))


def take_damage(amount, reason):
    global hp, shield

    if shield > 0:
        soaked = min(shield, amount)
        shield -= soaked
        amount -= soaked

    if amount <= 0:
        return

    hp -= amount
    if hp <= 0:
        hp = 0
        die(reason)


def announce(text, seconds=3.0):
    global banner, banner_timer

    banner = text
    banner_timer = seconds


def at_the_window():
    return not dead and on_island(frog_pos[0], frog_pos[1])


def buy_shield():
    global points, shield, shop_note, shop_note_timer

    if not at_the_window():
        return

    if shield >= SHIELD_MAX:
        shop_note = '"You are already wearing one, little one."'
    elif points < SHIELD_PRICE:
        shop_note = '"A shield is %d. You have %d."' % (SHIELD_PRICE, points)
    else:
        points -= SHIELD_PRICE
        shield = SHIELD_MAX
        shop_note = '"A skin of glass. It breaks so you do not."'

    shop_note_timer = 2.2


def on_wizard_island(x, y):
    return math.hypot(x - WIZ_X, y - WIZ_Y) <= WIZ_R


def at_the_wizard():
    return not dead and wizard_here and on_wizard_island(frog_pos[0], frog_pos[1])


def at_the_family():
    return not dead and family_home and on_wizard_island(frog_pos[0], frog_pos[1])


def talk_to_wizard():
    global talk_line, wizard_here, fly_aggro

    if not at_the_wizard():
        return

    talk_line += 1

    if talk_line < len(WIZARD_WORDS):
        return

    # he said his piece, and now he does the thing he warned you about
    reset_snake(alive=True)
    wizard_here = False
    talk_line = -1
    fly_aggro = FLY_AGGRO_WOKEN
    announce("THE REEDS OPEN.  THE SWARM SMELLS BLOOD.", 4.0)


def talk_to_family():
    global family_line

    if not at_the_family():
        return

    family_line += 1

    if family_line == len(FAMILY_WORDS):
        announce("THE GATE STANDS OPEN.  SOMETHING IS COUNTING CHILDREN.", 5.0)
    if family_line > len(FAMILY_WORDS) - 1:
        family_line = len(FAMILY_WORDS) - 1     # she has nothing more for now


def buy_ammo():
    global points, ammo, shop_note, shop_note_timer

    if not at_the_window():
        return

    if points < AMMO_PRICE:
        shop_note = '"No coin. Bring me flies, and we shall talk."'
    else:
        points -= AMMO_PRICE
        ammo += AMMO_PER_BUY
        shop_note = '"Five, counted into your claw."'

    shop_note_timer = 2.2


def pad_under(x, y):
    for cx, cy, radius in PADS:
        if math.hypot(x - cx, y - cy) <= radius:
            return (cx, cy, radius)
    return None


def on_island(x, y):
    return math.hypot(x - ISLAND_X, y - ISLAND_Y) <= ISLAND_R


def land(surface_z, pad):
    global grounded, standing_on, ground_z

    frog_pos[2] = surface_z
    ground_z = surface_z
    frog_vel[2] = 0.0
    frog_vel[0] *= LANDING_KEEP        # the landing soaks up most of the flight
    frog_vel[1] *= LANDING_KEEP
    grounded = True
    standing_on = pad


def die(reason):
    global dead, grounded, standing_on, death_text

    if dead:
        return
    dead = True
    death_text = reason
    grounded = False
    standing_on = None
    frog_vel[0] = frog_vel[1] = frog_vel[2] = 0.0


def drown():
    die("THE SWAMP GOT HIM")
    frog_pos[2] = WATER_Z - 40.0       # sunk in up to the eyes


def steer(dt):
    forward_x, forward_y = heading()
    right_x, right_y = sideways()

    push_x = push_y = 0.0
    if b'w' in keys_down:
        push_x += forward_x
        push_y += forward_y
    if b's' in keys_down:
        push_x -= forward_x
        push_y -= forward_y
    if b'a' in keys_down:
        push_x -= right_x
        push_y -= right_y
    if b'd' in keys_down:
        push_x += right_x
        push_y += right_y

    length = math.hypot(push_x, push_y)
    if length < 1e-6:
        return

    # normalised, or holding two keys at once would move you faster diagonally
    accel = (WALK_ACCEL if grounded else AIR_ACCEL) * dt
    frog_vel[0] += push_x / length * accel
    frog_vel[1] += push_y / length * accel

    cap = WALK_SPEED if grounded else MAX_SPEED
    speed = math.hypot(frog_vel[0], frog_vel[1])
    if speed > cap:
        frog_vel[0] *= cap / speed
        frog_vel[1] *= cap / speed


def clamp_to_arena():
    for axis in (0, 1):
        if frog_pos[axis] > ARENA:
            frog_pos[axis] = ARENA
            frog_vel[axis] = -abs(frog_vel[axis]) * 0.6
        elif frog_pos[axis] < -ARENA:
            frog_pos[axis] = -ARENA
            frog_vel[axis] = abs(frog_vel[axis]) * 0.6


def keep_on_pad(cx, cy, radius):
    dx = frog_pos[0] - cx
    dy = frog_pos[1] - cy
    distance = math.hypot(dx, dy)
    limit = max(20.0, radius - PAD_MARGIN)
    if distance <= limit or distance < 1e-6:
        return

    out_x, out_y = dx / distance, dy / distance
    frog_pos[0] = cx + out_x * limit
    frog_pos[1] = cy + out_y * limit

    # drop only the part of the speed pointing off the pad, so walking into
    # the rim slides you around it instead of stopping you dead
    outward = frog_vel[0] * out_x + frog_vel[1] * out_y
    if outward > 0.0:
        frog_vel[0] -= outward * out_x
        frog_vel[1] -= outward * out_y


def walk(dt):
    global grounded, standing_on, ground_z

    frog_pos[0] += frog_vel[0] * dt
    frog_pos[1] += frog_vel[1] * dt
    frog_vel[2] = 0.0

    slow = math.exp(-GROUND_DRAG * dt)
    frog_vel[0] *= slow
    frog_vel[1] *= slow

    frog_pos[2] = ground_z

    if standing_on is not None:
        keep_on_pad(*standing_on)
    else:
        clamp_to_arena()
        # neither island has a rail: walk off the edge and you are in the air
        if not (on_island(frog_pos[0], frog_pos[1])
                or on_wizard_island(frog_pos[0], frog_pos[1])):
            grounded = False
            standing_on = None


def update(dt):
    global grounded, game_time, shop_note_timer, banner_timer

    game_time += dt
    shop_note_timer = max(0.0, shop_note_timer - dt)
    banner_timer = max(0.0, banner_timer - dt)
    update_flies(dt, game_time)      # the swarm keeps circling even after you die
    update_snake(dt, game_time)
    update_bullets(dt)

    if dead:
        return

    steer(dt)

    if grounded:
        walk(dt)
        return

    frog_vel[2] += GRAVITY * dt
    drag = math.exp(-AIR_DRAG * dt)
    frog_vel[0] *= drag
    frog_vel[1] *= drag

    was = frog_pos[2]
    frog_pos[0] += frog_vel[0] * dt
    frog_pos[1] += frog_vel[1] * dt
    frog_pos[2] += frog_vel[2] * dt

    clamp_to_arena()

    if frog_vel[2] >= 0.0:
        return

    # the two islands are the highest things you can come down on
    if was >= ISLAND_Z >= frog_pos[2] and on_island(frog_pos[0], frog_pos[1]):
        land(ISLAND_Z, None)
        return

    if was >= WIZ_Z >= frog_pos[2] and on_wizard_island(frog_pos[0],
                                                        frog_pos[1]):
        land(WIZ_Z, None)
        return

    # landing on a pad: the feet were above it last frame and are below it now
    if was >= PAD_Z >= frog_pos[2]:
        pad = pad_under(frog_pos[0], frog_pos[1])
        if pad is not None:
            land(PAD_Z, pad)
            return

    # nothing under the frog but swamp
    if was >= WATER_Z >= frog_pos[2]:
        drown()


def update_camera(dt):
    # the camera chases the frog instead of snapping to it
    blend = 1.0 - math.exp(-6.0 * dt)
    for i in range(3):
        cam_look[i] += (frog_pos[i] - cam_look[i]) * blend


def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, view_w / float(view_h), 0.1, 12000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        # down at the frog's own eye, just in front of its face so the barrels
        # are still in shot
        forward_x, forward_y = heading()
        eye_x = frog_pos[0] + forward_x * 66.0
        eye_y = frog_pos[1] + forward_y * 66.0
        eye_z = frog_pos[2] - FROG_LOW + FACE_Z + 26.0
        gluLookAt(eye_x, eye_y, eye_z,
                  eye_x + forward_x * 600.0, eye_y + forward_y * 600.0, eye_z,
                  0, 0, 1)
        return

    # the camera sits behind the frog's shoulders: 90 degrees back from the way
    # it faces, plus whatever the arrow keys have peeked around
    radians = math.radians(frog_yaw - 90.0 + cam_offset)
    x = cam_look[0] + cam_radius * math.cos(radians)
    y = cam_look[1] + cam_radius * math.sin(radians)

    gluLookAt(x, y, cam_look[2] + cam_height,       # where the camera is
              cam_look[0], cam_look[1], cam_look[2] + FACE_Z,
              0, 0, 1)                              # z is up


# ============================================================== callbacks ====

def new_round():
    global frog_yaw, grounded, standing_on, ground_z
    global hp, ammo, points, shield, fire_timer, dead
    global wizard_here, talk_line, family_line, family_home, fly_aggro
    global banner_timer

    frog_pos[0], frog_pos[1], frog_pos[2] = 0.0, 0.0, PAD_Z
    frog_vel[0] = frog_vel[1] = frog_vel[2] = 0.0
    frog_yaw = 0.0
    grounded = True
    standing_on = PADS[0]
    ground_z = PAD_Z

    hp = MAX_HP
    ammo = START_AMMO
    points = 0
    shield = 0
    bullets.clear()
    fire_timer = 0.0
    dead = False
    keys_down.clear()

    reset_snake(alive=False)
    wizard_here = True
    talk_line = -1
    family_line = -1
    family_home = False
    fly_aggro = FLY_AGGRO
    banner_timer = 0.0


def grab_mouse(on):
    global mouse_look

    mouse_look = on
    if on:
        # start from the middle, so the first move cannot snap the frog round
        glutWarpPointer(view_w // 2, view_h // 2)


def keyboardListener(key, x, y):
    global frog_yaw, grounded, standing_on, ground_z
    global hp, ammo, points, fire_timer, dead, mouse_look
    global wizard_here, talk_line, family_home, fly_aggro, banner_timer
    global family_line, shield, first_person, screen, menu_index, menu_note

    key = key.lower()

    # --- the menus own the keyboard while they are up --------------------
    if screen != "playing":
        if key in (b'\r', b'\n'):
            if screen == "cheats":
                screen = "title"
            else:
                choose_menu()
        elif key == b'\x1b' and screen == "cheats":
            screen = "title"
        elif key.isdigit() and screen == "title":
            picked = int(key) - 1
            if 0 <= picked < len(MENU):
                menu_index = picked
                choose_menu()
        glutPostRedisplay()
        return

    # escape drops out of the game and back to the menu
    if key == b'\x1b':
        grab_mouse(False)
        keys_down.clear()
        screen = "title"
        menu_index = 1                  # sitting on PLAY AGAIN
        menu_note = ""
        glutPostRedisplay()
        return

    # movement keys are remembered, not acted on: steer() reads this set every
    # frame for as long as the key is held
    if key in (b'w', b'a', b's', b'd'):
        keys_down.add(key)

    # hand the mouse back, or take it again
    if key == b'm':
        grab_mouse(not mouse_look)

    # buy bullets, if you are stood at the white frog's window
    if key == b'b':
        buy_ammo()

    # and a shield, from the same window
    if key == b'g':
        buy_shield()

    # talk: to the black frog, or to the family once they are home
    if key == b't':
        talk_to_wizard()
        talk_to_family()

    # first person, down at the frog's eye
    if key == b'f':
        first_person = not first_person

    # cheat: a purse full of points
    if key == b'p':
        points += CHEAT_POINTS
        announce("+%d POINTS" % CHEAT_POINTS, 1.4)

    # cheat: strike the serpent dead wherever it is, with everything that
    # follows from killing it properly - the points, the family, the lot
    if key == b'k' and snake["alive"]:
        if hurt_snake(snake["hp"]):
            announce("THE SERPENT IS DEAD.  THEY ARE COMING HOME.", 6.0)

    # jump off whatever you are standing on. in the air it does nothing, so
    # you cannot save a bad jump halfway across
    if key == b' ' and grounded and not dead:
        frog_vel[2] = JUMP_V
        grounded = False
        standing_on = None

    # start the round again on the middle pad
    if key == b'r':
        new_round()

    glutPostRedisplay()


def keyboardUpListener(key, x, y):
    keys_down.discard(key.lower())


def specialKeyListener(key, x, y):
    global cam_offset, cam_height, menu_index

    # on the menus the arrows pick a line instead of moving the camera
    if screen != "playing":
        if screen == "title":
            if key == GLUT_KEY_UP:
                menu_index = (menu_index - 1) % len(MENU)
            if key == GLUT_KEY_DOWN:
                menu_index = (menu_index + 1) % len(MENU)
        glutPostRedisplay()
        return

    if key == GLUT_KEY_LEFT:
        cam_offset -= 4.0
    if key == GLUT_KEY_RIGHT:
        cam_offset += 4.0
    if key == GLUT_KEY_UP:
        cam_height = min(1200.0, cam_height + 25.0)
    if key == GLUT_KEY_DOWN:
        cam_height = max(-100.0, cam_height - 25.0)

    glutPostRedisplay()


def reshapeListener(width, height):
    global view_w, view_h

    view_w = max(1, width)
    view_h = max(1, height)


def mouseListener(button, state, x, y):
    if screen != "playing":
        return

    # the buttons only ever fire the gun. taking and releasing the mouse for
    # aiming is M's job and nothing else's
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        shoot()
        glutPostRedisplay()


def mouseMotion(x, y):
    global frog_yaw, cam_height

    if not mouse_look or screen != "playing":
        return

    middle_x, middle_y = view_w // 2, view_h // 2
    if x == middle_x and y == middle_y:
        return

    # left and right is the whole of the aim: shooting is flat
    frog_yaw -= (x - middle_x) * MOUSE_SENS
    frog_yaw %= 360.0

    cam_height = max(-100.0, min(1200.0,
                                 cam_height - (y - middle_y) * MOUSE_PITCH))

    glutWarpPointer(middle_x, middle_y)


def tick(_value):
    global last_clock, next_frame

    now = time.perf_counter()
    # a long stall (dragging the window, a breakpoint) must not teleport the frog
    step = min(now - last_clock, 0.05)
    last_clock = now

    # the swamp holds its breath while a menu is up
    if screen == "playing":
        update(step)
        update_camera(step)
    glutPostRedisplay()

    next_frame += FRAME_TIME
    wait = next_frame - time.perf_counter()
    if wait < 0.0:
        next_frame = time.perf_counter()      # fell behind, stop chasing
        wait = 0.0
    glutTimerFunc(max(1, int(wait * 1000.0)), tick, 0)


def draw_shop():
    left, bottom, width, height = 246, 88, 508, 186
    draw_panel(left, bottom, width, height, PANEL, PANEL_EDGE)

    draw_text(left + 24, bottom + height - 32, "THE PALE ONE AT THE WINDOW",
              GLUT_BITMAP_TIMES_ROMAN_24, (0.82, 0.95, 0.64))
    draw_text(left + 24, bottom + height - 62,
              '"Flies for coin, coin for powder, little one."',
              GLUT_BITMAP_HELVETICA_18, (0.86, 0.88, 0.84))
    draw_text(left + 24, bottom + height - 86,
              '"Press  B  and five shots fall into your pouch."',
              GLUT_BITMAP_HELVETICA_18, (0.86, 0.88, 0.84))
    draw_text(left + 24, bottom + height - 108,
              '"Press  G  for a skin of glass. Fifty of your points."',
              GLUT_BITMAP_HELVETICA_18, (0.72, 0.86, 0.96))
    draw_text(left + 24, bottom + height - 140,
              "purse  %d points     pouch  %d bullets     glass  %d"
              % (points, ammo, shield),
              GLUT_BITMAP_HELVETICA_18, (1.0, 0.9, 0.45))

    if shop_note_timer > 0.0:
        draw_text(left + 24, bottom + 18, shop_note,
                  GLUT_BITMAP_HELVETICA_18, (0.75, 0.95, 0.70))


def draw_wizard_talk():
    left, bottom, width, height = 210, 88, 580, 128
    draw_panel(left, bottom, width, height, PANEL, (0.42, 0.30, 0.62))

    draw_text(left + 24, bottom + height - 32, "THE BLACK FROG UNDER THE TREE",
              GLUT_BITMAP_TIMES_ROMAN_24, (0.78, 0.68, 0.96))

    if talk_line < 0:
        draw_text(left + 24, bottom + height - 68,
                  "He is looking at you. He has been for a while.",
                  GLUT_BITMAP_HELVETICA_18, (0.86, 0.88, 0.84))
        draw_text(left + 24, bottom + 20, "press  T  to speak to him",
                  GLUT_BITMAP_HELVETICA_18, (0.75, 0.95, 0.70))
        return

    draw_text(left + 24, bottom + height - 68, WIZARD_WORDS[talk_line],
              GLUT_BITMAP_HELVETICA_18, (0.90, 0.92, 0.88))

    if talk_line == len(WIZARD_WORDS) - 1:
        draw_text(left + 24, bottom + 20,
                  "press  T  to wake it   -   there is no putting it back",
                  GLUT_BITMAP_HELVETICA_18, (1.0, 0.62, 0.55))
    else:
        draw_text(left + 24, bottom + 20, "press  T",
                  GLUT_BITMAP_HELVETICA_18, (0.75, 0.95, 0.70))


def choose_menu():
    global screen, menu_note

    picked = MENU[menu_index]
    menu_note = ""

    if picked in ("PLAY", "PLAY AGAIN"):
        new_round()
        screen = "playing"
    elif picked == "NEXT LEVEL":
        menu_note = "The gate is open, but there is nothing through it yet."
    elif picked == "CHEAT KEYS":
        screen = "cheats"
    elif picked == "EXIT":
        grab_mouse(False)
        # glutLeaveMainLoop is a freeglut extra. if this GLUT has not got it,
        # walk out the hard way rather than crash on the way to the door
        if "glutLeaveMainLoop" in globals():
            glutLeaveMainLoop()
        else:
            os._exit(0)


def draw_title():
    draw_panel(140, 96, 720, 610, PANEL, PANEL_EDGE)

    draw_text(300, 640, "T H E   G R I M M", GLUT_BITMAP_TIMES_ROMAN_24,
              (0.82, 0.96, 0.62))

    y = 590
    for row in STORY:
        if row:
            draw_text(178, y, row, GLUT_BITMAP_HELVETICA_18, (0.84, 0.86, 0.82))
        y -= 26

    y -= 20
    for i, item in enumerate(MENU):
        chosen = i == menu_index
        if chosen:
            draw_text(206, y, ">", GLUT_BITMAP_HELVETICA_18, (1.0, 0.9, 0.45))
        draw_text(238, y, item, GLUT_BITMAP_TIMES_ROMAN_24,
                  (1.0, 0.94, 0.60) if chosen else (0.58, 0.62, 0.58))
        y -= 38

    if menu_note:
        draw_text(178, 150, menu_note, GLUT_BITMAP_HELVETICA_18,
                  (1.0, 0.72, 0.55))
    draw_text(178, 120, "UP / DOWN to choose      ENTER to take it",
              GLUT_BITMAP_HELVETICA_18, (0.70, 0.90, 0.68))


def draw_cheats():
    draw_panel(180, 200, 640, 400, PANEL, PANEL_EDGE)

    draw_text(300, 552, "T H E   C H E A T   K E Y S",
              GLUT_BITMAP_TIMES_ROMAN_24, (0.82, 0.96, 0.62))

    y = 496
    for key, what in CHEAT_KEYS:
        draw_text(226, y, key, GLUT_BITMAP_TIMES_ROMAN_24, (1.0, 0.9, 0.45))
        draw_text(300, y, what, GLUT_BITMAP_HELVETICA_18, (0.86, 0.88, 0.84))
        y -= 42

    draw_text(226, 226, "ENTER or ESC to go back", GLUT_BITMAP_HELVETICA_18,
              (0.70, 0.90, 0.68))


def draw_family_talk():
    left, bottom, width, height = 190, 88, 620, 128
    draw_panel(left, bottom, width, height, PANEL, (0.34, 0.58, 0.36))

    draw_text(left + 24, bottom + height - 32, "YOUR WIFE, UNDER THE TREE",
              GLUT_BITMAP_TIMES_ROMAN_24, (0.72, 0.94, 0.66))

    if family_line < 0:
        draw_text(left + 24, bottom + height - 68,
                  "She has hold of both children and will not let go.",
                  GLUT_BITMAP_HELVETICA_18, (0.86, 0.88, 0.84))
        draw_text(left + 24, bottom + 20, "press  T  to listen",
                  GLUT_BITMAP_HELVETICA_18, (0.75, 0.95, 0.70))
        return

    draw_text(left + 24, bottom + height - 68, FAMILY_WORDS[family_line],
              GLUT_BITMAP_HELVETICA_18, (0.90, 0.92, 0.88))

    if family_line < len(FAMILY_WORDS) - 1:
        draw_text(left + 24, bottom + 20, "press  T",
                  GLUT_BITMAP_HELVETICA_18, (0.75, 0.95, 0.70))
    else:
        draw_text(left + 24, bottom + 20,
                  "the gate is standing right there, and it is not finished",
                  GLUT_BITMAP_HELVETICA_18, (1.0, 0.72, 0.55))


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    # the whole window, whatever size the machine gave us
    glViewport(0, 0, view_w, view_h)

    setupCamera()

    draw_water()
    draw_border()
    draw_island()
    draw_house()
    draw_window_frog()
    draw_wizard_island()
    draw_wizard()
    draw_family()
    draw_lilypads()
    draw_snake()
    draw_flies()
    draw_venom()
    draw_bullets()
    draw_frog()

    if screen == "title":
        draw_title()
        glutSwapBuffers()
        return

    if screen == "cheats":
        draw_cheats()
        glutSwapBuffers()
        return

    # HP goes red as it runs out, so you feel it without reading the number
    hurt = 1.0 - hp / float(MAX_HP)
    draw_text(14, WIN_H - 32, "HP  %d / %d" % (hp, MAX_HP),
              GLUT_BITMAP_HELVETICA_18, (1.0, 1.0 - hurt * 0.8, 1.0 - hurt * 0.8))
    if shield > 0:
        draw_text(150, WIN_H - 32, "SHIELD  %d" % shield,
                  GLUT_BITMAP_HELVETICA_18, SHIELD_BLUE)
    draw_text(14, WIN_H - 56, "AMMO  %d" % ammo, GLUT_BITMAP_HELVETICA_18,
              (1.0, 0.45, 0.4) if ammo < SHOT_COST else (1, 1, 1))
    draw_text(14, WIN_H - 80, "POINTS  %d" % points, GLUT_BITMAP_HELVETICA_18,
              (1.0, 0.9, 0.45))

    if snake["alive"]:
        left = snake["hp"] / float(SNAKE_HP)
        # the red bar has to sit nearer than its own backing, or it is binned
        draw_panel(WIN_W - 274, WIN_H - 46, 260, 22, (0.12, 0.06, 0.07))
        draw_panel(WIN_W - 274, WIN_H - 46, 260 * left, 22, (0.62, 0.20, 0.22),
                   depth=PANEL_FILL_Z + 0.1)
        draw_text(WIN_W - 268, WIN_H - 40,
                  "SERPENT   %d / %d" % (snake["hp"], SNAKE_HP))

    if banner_timer > 0.0:
        draw_text(300, 560, banner, GLUT_BITMAP_TIMES_ROMAN_24, (1.0, 0.9, 0.5))

    if at_the_window():
        draw_shop()

    if at_the_wizard():
        draw_wizard_talk()

    if at_the_family():
        draw_family_talk()

    if not mouse_look:
        draw_text(14, 14, "press M to aim with the mouse    -    click to fire")

    if dead:
        draw_text(360, 470, death_text, GLUT_BITMAP_TIMES_ROMAN_24,
                  (1.0, 0.55, 0.45))
        draw_text(392, 436, "press R to go again")

    glutSwapBuffers()


def main():
    global last_clock, next_frame

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"THE GRIMM - the frog")

    # without this the parts drawn first paint over the ones behind them
    glEnable(GL_DEPTH_TEST)
    glClearColor(0.07, 0.09, 0.13, 1.0)

    last_clock = time.perf_counter()
    next_frame = last_clock

    # without this, holding a key makes windows fire a stream of press and
    # release pairs, and the frog stutters instead of accelerating. it is a
    # freeglut extra, so only ask for it if this GLUT has it
    if "glutIgnoreKeyRepeat" in globals():
        glutIgnoreKeyRepeat(1)

    glutDisplayFunc(showScreen)
    glutReshapeFunc(reshapeListener)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    # not part of the course template: mouse aiming and held-down keys
    glutPassiveMotionFunc(mouseMotion)
    glutKeyboardUpFunc(keyboardUpListener)
    # a timer instead of glutIdleFunc: the idle callback is a spin loop that
    # pegs a core and hammers the GPU, this one sleeps between frames
    glutTimerFunc(1, tick, 0)

    glutMainLoop()


if __name__ == "__main__":
    main()

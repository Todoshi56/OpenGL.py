from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import time
import random

# ---------------- Window ----------------#need to be alittle big 
WIN_W = 500
WIN_H = 700

# ---------------- Game State ----------------
game_paused = False
game_over = False
cheat_mode = False
score = 0
last_time = time.time()

# Catcher (trapezoid) properties# the wide need to a little smaller
catcher_w = 110
catcher_h = 22
catcher_x = WIN_W / 2.0
catcher_y = 40
catcher_speed = 320.0            # pixels / second
catcher_color = (1.0, 1.0, 1.0)  # normal: white; game over: red

# Diamond properties
diamond_x = 0.0
diamond_y = 0.0
diamond_hw = 14   # half width
diamond_hh = 20   # half height
diamond_speed = 160.0
diamond_accel_per_catch = 12.0
diamond_accel_per_sec   = 6.0    # gradual time-based ramp-up
diamond_color = (1.0, 1.0, 0.0)

# Arrow-key state via last-press timestamp
# (Holding a key generates OS auto-repeat events; if we don't get one
# for 0.1s we treat the key as released. This avoids glutSpecialUpFunc.)
last_left_press = 0.0
last_right_press = 0.0

# ---------------- Zone Conversion ----------------
def find_zone(dx, dy):
    if abs(dx) >= abs(dy):
        if dx >= 0 and dy >= 0: return 0
        if dx <  0 and dy >= 0: return 3
        if dx <  0 and dy <  0: return 4
        return 7
    else:
        if dx >= 0 and dy >= 0: return 1
        if dx <  0 and dy >= 0: return 2
        if dx <  0 and dy <  0: return 5
        return 6

def to_zone0(x, y, zone):
    if zone == 0: return  x,  y
    if zone == 1: return  y,  x
    if zone == 2: return  y, -x
    if zone == 3: return -x,  y
    if zone == 4: return -x, -y
    if zone == 5: return -y, -x
    if zone == 6: return -y,  x
    return x, -y  # zone 7

def from_zone0(x, y, zone):
    if zone == 0: return  x,  y
    if zone == 1: return  y,  x
    if zone == 2: return -y,  x
    if zone == 3: return -x,  y
    if zone == 4: return -x, -y
    if zone == 5: return -y, -x
    if zone == 6: return  y, -x
    return x, -y  # zone 7

# ---------------- Midpoint Line Drawing ----------------
def midpoint_line(x1, y1, x2, y2):
    x1 = int(round(x1)); y1 = int(round(y1))
    x2 = int(round(x2)); y2 = int(round(y2))

    dx0 = x2 - x1
    dy0 = y2 - y1
    zone = find_zone(dx0, dy0)

    xa, ya = to_zone0(x1, y1, zone)
    xb, yb = to_zone0(x2, y2, zone)

    if xa > xb:
        xa, xb = xb, xa
        ya, yb = yb, ya

    dx = xb - xa
    dy = yb - ya
    d = 2 * dy - dx
    incE  = 2 * dy
    incNE = 2 * (dy - dx)

    x = xa
    y = ya
    glBegin(GL_POINTS)
    while x <= xb:
        px, py = from_zone0(x, y, zone)
        glVertex2f(px, py)
        if d > 0:
            d += incNE
            y += 1
        else:
            d += incE
        x += 1
    glEnd()

def draw_line(x1, y1, x2, y2, r, g, b):
    glColor3f(r, g, b)
    midpoint_line(x1, y1, x2, y2)

# ---------------- Shape Helpers ----------------
def draw_diamond(cx, cy, hw, hh, color):
    r, g, b = color
    top    = (cx, cy + hh)
    right  = (cx + hw, cy)
    bottom = (cx, cy - hh)
    left   = (cx - hw, cy)
    draw_line(top[0],    top[1],    right[0],  right[1],  r, g, b)
    draw_line(right[0],  right[1],  bottom[0], bottom[1], r, g, b)
    draw_line(bottom[0], bottom[1], left[0],   left[1],   r, g, b)
    draw_line(left[0],   left[1],   top[0],    top[1],    r, g, b)

def draw_catcher(cx, cy, w, h, color):
    r, g, b = color
    tl = (cx - w * 0.35, cy + h)
    tr = (cx + w * 0.35, cy + h)
    bl = (cx - w * 0.50, cy)
    br = (cx + w * 0.50, cy)
    draw_line(tl[0], tl[1], tr[0], tr[1], r, g, b)
    draw_line(tr[0], tr[1], br[0], br[1], r, g, b)
    draw_line(br[0], br[1], bl[0], bl[1], r, g, b)
    draw_line(bl[0], bl[1], tl[0], tl[1], r, g, b)

def draw_restart_btn(cx, cy):
    r, g, b = 0.0, 0.9, 0.9   # bright teal
    # arrow shaft
    draw_line(cx - 22, cy, cx + 22, cy, r, g, b)
    # arrow head (two lines forming '<')
    draw_line(cx - 22, cy, cx - 8, cy + 12, r, g, b)
    draw_line(cx - 22, cy, cx - 8, cy - 12, r, g, b)

def draw_pause_btn(cx, cy):
    r, g, b = 1.0, 0.6, 0.0
    if not game_paused:
        # two vertical bars
        draw_line(cx - 7, cy - 15, cx - 7, cy + 15, r, g, b)
        draw_line(cx + 7, cy - 15, cx + 7, cy + 15, r, g, b)
    else:
        # play triangle
        draw_line(cx - 10, cy - 15, cx - 10, cy + 15, r, g, b)
        draw_line(cx - 10, cy + 15, cx + 15, cy,       r, g, b)
        draw_line(cx + 15, cy,       cx - 10, cy - 15, r, g, b)

def draw_exit_btn(cx, cy):
    r, g, b = 1.0, 0.2, 0.2
    draw_line(cx - 15, cy - 15, cx + 15, cy + 15, r, g, b)
    draw_line(cx - 15, cy + 15, cx + 15, cy - 15, r, g, b)

# ---------------- Game Logic ----------------
def random_color():
    palette = [
        (1.0, 1.0, 0.0),
        (0.0, 1.0, 1.0),
        (1.0, 0.4, 0.8),
        (0.4, 1.0, 0.4),
        (1.0, 0.6, 0.2),
        (0.6, 0.6, 1.0),
    ]
    return random.choice(palette)

def spawn_diamond():
    global diamond_x, diamond_y, diamond_color
    diamond_x = random.randint(30 + diamond_hw, WIN_W - 30 - diamond_hw)
    diamond_y = WIN_H - 120
    diamond_color = random_color()

def reset_game():
    global score, game_over, game_paused, diamond_speed, catcher_x, catcher_color
    score = 0
    game_over = False
    game_paused = False
    diamond_speed = 160.0
    catcher_x = WIN_W / 2.0
    catcher_color = (1.0, 1.0, 1.0)
    spawn_diamond()
    print("Starting Over!")

def aabb(b1, b2):
    return (b1[0] < b2[0] + b2[2] and
            b1[0] + b1[2] > b2[0] and
            b1[1] < b2[1] + b2[3] and
            b1[1] + b1[3] > b2[1])

# ---------------- Callbacks ----------------
def display():
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()

    # UI buttons
    draw_restart_btn(60, WIN_H - 40)
    draw_pause_btn(WIN_W // 2, WIN_H - 40)
    draw_exit_btn(WIN_W - 60, WIN_H - 40)

    # Catcher
    draw_catcher(catcher_x, catcher_y, catcher_w, catcher_h, catcher_color)

    # Diamond vanishes on game over
    if not game_over:
        draw_diamond(diamond_x, diamond_y, diamond_hw, diamond_hh, diamond_color)

    glutSwapBuffers()

def animate():
    global last_time, diamond_y, catcher_x, score, game_over
    global diamond_speed, diamond_color, catcher_color

    now = time.time()
    dt = now - last_time
    last_time = now
    if dt > 0.1:
        dt = 0.1  # avoid big jumps if window was frozen

    if game_over or game_paused:
        glutPostRedisplay()
        return

    if cheat_mode:
        # Auto-chase the diamond's x at catcher_speed (no teleport)
        step = catcher_speed * dt
        if diamond_x > catcher_x + step:
            catcher_x += step
        elif diamond_x < catcher_x - step:
            catcher_x -= step
        else:
            catcher_x = diamond_x
    else:
        # Manual catcher movement based on recent key events
        if now - last_left_press < 0.12:
            catcher_x -= catcher_speed * dt
        if now - last_right_press < 0.12:
            catcher_x += catcher_speed * dt

    half = catcher_w * 0.5
    if catcher_x - half < 0:
        catcher_x = half
    if catcher_x + half > WIN_W:
        catcher_x = WIN_W - half

    # Diamond falls, with gradual time-based speed ramp
    diamond_speed += diamond_accel_per_sec * dt
    diamond_y -= diamond_speed * dt

    # Collision
    d_box = (diamond_x - diamond_hw, diamond_y - diamond_hh,
             diamond_hw * 2, diamond_hh * 2)
    c_box = (catcher_x - half, catcher_y,
             catcher_w, catcher_h)

    if aabb(d_box, c_box):
        score += 1
        print("Score:", score)
        diamond_speed += diamond_accel_per_catch
        spawn_diamond()
    elif diamond_y + diamond_hh < 0:
        game_over = True
        diamond_color = (1.0, 0.2, 0.2)
        catcher_color = (1.0, 0.2, 0.2)
        print("Game Over!")
        print("Score:", score)

    glutPostRedisplay()

def special_down(key, x, y):
    global last_left_press, last_right_press
    if game_over or game_paused or cheat_mode:
        return
    now = time.time()
    if key == GLUT_KEY_LEFT:
        last_left_press = now
    elif key == GLUT_KEY_RIGHT:
        last_right_press = now

def keyboard(key, x, y):
    global cheat_mode
    if key == b'c' or key == b'C':
        cheat_mode = not cheat_mode
        if cheat_mode:
            print("Cheat Mode: ON")
        else:
            print("Cheat Mode: OFF")

def mouse(button, state, x, y):
    global game_paused
    if state != GLUT_DOWN or button != GLUT_LEFT_BUTTON:
        return
    my = WIN_H - y
    mx = x
    # Restart button hit-box
    if 30 <= mx <= 90 and WIN_H - 65 <= my <= WIN_H - 15:
        reset_game()
        return
    # Pause / play button hit-box
    if WIN_W // 2 - 20 <= mx <= WIN_W // 2 + 20 and WIN_H - 65 <= my <= WIN_H - 15:
        if not game_over:
            game_paused = not game_paused
        return
    # Exit button hit-box
    if WIN_W - 90 <= mx <= WIN_W - 30 and WIN_H - 65 <= my <= WIN_H - 15:
        print("Goodbye! Final Score:", score)
        glutLeaveMainLoop()
        return

# ---------------- Init / Main ----------------
def init():
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glPointSize(2.0)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, WIN_W, 0, WIN_H, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def main():
    global last_time
    glutInit()
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(100, 40)
    glutCreateWindow(b"Catch the Diamonds!")
    init()
    spawn_diamond()
    last_time = time.time()
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutSpecialFunc(special_down)
    glutKeyboardFunc(keyboard)
    glutMouseFunc(mouse)
    glutMainLoop()

if __name__ == "__main__":
    main()
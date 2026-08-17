from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import time
import random

SCR_W = 540
SCR_H = 720

is_paused = False
is_over = False
auto_play = False
points = 0
prev_tick = time.time()

bowl_w = 100
bowl_h = 20
bowl_x = SCR_W / 2.0
bowl_y = 45
bowl_speed = 340.0
bowl_col = (1.0, 1.0, 1.0)

gem_x = 0.0
gem_y = 0.0
gem_hw = 13
gem_hh = 22
gem_speed = 150.0
catch_boost = 10.0
time_boost = 5.0
gem_col = (1.0, 1.0, 0.0)

lp_left = 0.0
lp_right = 0.0


def get_zone(dx, dy):
    if abs(dx) >= abs(dy):
        if dx >= 0 and dy >= 0:
            return 0
        if dx < 0 and dy >= 0:
            return 3
        if dx < 0 and dy < 0:
            return 4
        return 7
    if dx >= 0 and dy >= 0:
        return 1
    if dx < 0 and dy >= 0:
        return 2
    if dx < 0 and dy < 0:
        return 5
    return 6


def zone_to_z0(x, y, z):
    if z == 0:
        return x, y
    if z == 1:
        return y, x
    if z == 2:
        return y, -x
    if z == 3:
        return -x, y
    if z == 4:
        return -x, -y
    if z == 5:
        return -y, -x
    if z == 6:
        return -y, x
    return x, -y


def zone_from_z0(x, y, z):
    if z == 0:
        return x, y
    if z == 1:
        return y, x
    if z == 2:
        return -y, x
    if z == 3:
        return -x, y
    if z == 4:
        return -x, -y
    if z == 5:
        return -y, -x
    if z == 6:
        return y, -x
    return x, -y


def mp_line(x1, y1, x2, y2):
    x1 = int(round(x1))
    y1 = int(round(y1))
    x2 = int(round(x2))
    y2 = int(round(y2))

    raw_dx = x2 - x1
    raw_dy = y2 - y1
    z = get_zone(raw_dx, raw_dy)

    ax, ay = zone_to_z0(x1, y1, z)
    bx, by = zone_to_z0(x2, y2, z)

    if ax > bx:
        ax, bx = bx, ax
        ay, by = by, ay

    dx = bx - ax
    dy = by - ay
    d = 2 * dy - dx
    step_e = 2 * dy
    step_ne = 2 * (dy - dx)

    cx = ax
    cy = ay
    glBegin(GL_POINTS)
    while cx <= bx:
        ox, oy = zone_from_z0(cx, cy, z)
        glVertex2f(ox, oy)
        if d > 0:
            d += step_ne
            cy += 1
        else:
            d += step_e
        cx += 1
    glEnd()


def line_draw(x1, y1, x2, y2, r, g, b):
    glColor3f(r, g, b)
    mp_line(x1, y1, x2, y2)


def render_gem(cx, cy, hw, hh, col):
    r, g, b = col
    tp = (cx, cy + hh)
    rt = (cx + hw, cy)
    bt = (cx, cy - hh)
    lf = (cx - hw, cy)
    line_draw(tp[0], tp[1], rt[0], rt[1], r, g, b)
    line_draw(rt[0], rt[1], bt[0], bt[1], r, g, b)
    line_draw(bt[0], bt[1], lf[0], lf[1], r, g, b)
    line_draw(lf[0], lf[1], tp[0], tp[1], r, g, b)


def render_bowl(cx, cy, w, h, col):
    r, g, b = col
    tl = (cx - w * 0.35, cy + h)
    tr = (cx + w * 0.35, cy + h)
    bl = (cx - w * 0.50, cy)
    br = (cx + w * 0.50, cy)
    line_draw(tl[0], tl[1], tr[0], tr[1], r, g, b)
    line_draw(tr[0], tr[1], br[0], br[1], r, g, b)
    line_draw(br[0], br[1], bl[0], bl[1], r, g, b)
    line_draw(bl[0], bl[1], tl[0], tl[1], r, g, b)


def render_reset(cx, cy):
    r, g, b = 0.0, 0.9, 0.9
    line_draw(cx - 20, cy, cx + 20, cy, r, g, b)
    line_draw(cx - 20, cy, cx - 7, cy + 11, r, g, b)
    line_draw(cx - 20, cy, cx - 7, cy - 11, r, g, b)


def render_toggle(cx, cy):
    r, g, b = 1.0, 0.6, 0.0
    if not is_paused:
        line_draw(cx - 6, cy - 14, cx - 6, cy + 14, r, g, b)
        line_draw(cx + 6, cy - 14, cx + 6, cy + 14, r, g, b)
    else:
        line_draw(cx - 9, cy - 14, cx - 9, cy + 14, r, g, b)
        line_draw(cx - 9, cy + 14, cx + 14, cy, r, g, b)
        line_draw(cx + 14, cy, cx - 9, cy - 14, r, g, b)


def render_close(cx, cy):
    r, g, b = 1.0, 0.25, 0.25
    line_draw(cx - 14, cy - 14, cx + 14, cy + 14, r, g, b)
    line_draw(cx - 14, cy + 14, cx + 14, cy - 14, r, g, b)


def pick_color():
    palette = [
        (1.0, 0.95, 0.15),
        (0.20, 0.95, 0.95),
        (1.0, 0.45, 0.85),
        (0.35, 0.95, 0.45),
        (1.0, 0.55, 0.20),
        (0.65, 0.60, 1.0),
    ]
    return random.choice(palette)


def new_gem():
    global gem_x, gem_y, gem_col
    gem_x = random.randint(35 + gem_hw, SCR_W - 35 - gem_hw)
    gem_y = SCR_H - 130
    gem_col = pick_color()


def restart_game():
    global points, is_over, is_paused, gem_speed, bowl_x, bowl_col
    points = 0
    is_over = False
    is_paused = False
    gem_speed = 150.0
    bowl_x = SCR_W / 2.0
    bowl_col = (1.0, 1.0, 1.0)
    new_gem()
    print("Starting Over!")


def boxes_overlap(a, b):
    return (a[0] < b[0] + b[2] and
            a[0] + a[2] > b[0] and
            a[1] < b[1] + b[3] and
            a[1] + a[3] > b[1])


def show():
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()

    render_reset(55, SCR_H - 38)
    render_toggle(SCR_W // 2, SCR_H - 38)
    render_close(SCR_W - 55, SCR_H - 38)

    render_bowl(bowl_x, bowl_y, bowl_w, bowl_h, bowl_col)

    if not is_over:
        render_gem(gem_x, gem_y, gem_hw, gem_hh, gem_col)

    glutSwapBuffers()


def tick():
    global prev_tick, gem_y, bowl_x, points, is_over
    global gem_speed, gem_col, bowl_col

    now = time.time()
    dt = now - prev_tick
    prev_tick = now
    if dt > 0.1:
        dt = 0.1

    if is_over or is_paused:
        glutPostRedisplay()
        return

    if auto_play:
        step = bowl_speed * dt
        if gem_x > bowl_x + step:
            bowl_x += step
        elif gem_x < bowl_x - step:
            bowl_x -= step
        else:
            bowl_x = gem_x
    else:
        if now - lp_left < 0.12:
            bowl_x -= bowl_speed * dt
        if now - lp_right < 0.12:
            bowl_x += bowl_speed * dt

    half = bowl_w * 0.5
    if bowl_x - half < 0:
        bowl_x = half
    if bowl_x + half > SCR_W:
        bowl_x = SCR_W - half

    gem_speed += time_boost * dt
    gem_y -= gem_speed * dt

    ga = (gem_x - gem_hw, gem_y - gem_hh, gem_hw * 2, gem_hh * 2)
    bb = (bowl_x - half, bowl_y, bowl_w, bowl_h)

    if boxes_overlap(ga, bb):
        points += 1
        print("Score:", points)
        gem_speed += catch_boost
        new_gem()
    elif gem_y + gem_hh < 0:
        is_over = True
        gem_col = (1.0, 0.25, 0.25)
        bowl_col = (1.0, 0.25, 0.25)
        print("Game Over!")
        print("Score:", points)

    glutPostRedisplay()


def arrow_pressed(key, x, y):
    global lp_left, lp_right
    if is_over or is_paused or auto_play:
        return
    now = time.time()
    if key == GLUT_KEY_LEFT:
        lp_left = now
    elif key == GLUT_KEY_RIGHT:
        lp_right = now


def key_pressed(key, x, y):
    global auto_play
    if key == b'c' or key == b'C':
        auto_play = not auto_play
        if auto_play:
            print("Cheat Mode: ON")
        else:
            print("Cheat Mode: OFF")


def click_handler(button, state, x, y):
    global is_paused
    if state != GLUT_DOWN or button != GLUT_LEFT_BUTTON:
        return
    my = SCR_H - y
    mx = x
    if 25 <= mx <= 85 and SCR_H - 62 <= my <= SCR_H - 14:
        restart_game()
        return
    if SCR_W // 2 - 18 <= mx <= SCR_W // 2 + 18 and SCR_H - 62 <= my <= SCR_H - 14:
        if not is_over:
            is_paused = not is_paused
        return
    if SCR_W - 85 <= mx <= SCR_W - 25 and SCR_H - 62 <= my <= SCR_H - 14:
        print("Goodbye! Score:", points)
        glutLeaveMainLoop()
        return


def setup():
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glPointSize(2.0)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, SCR_W, 0, SCR_H, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def run():
    global prev_tick
    glutInit()
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
    glutInitWindowSize(SCR_W, SCR_H)
    glutInitWindowPosition(120, 45)
    glutCreateWindow(b"Catch the Diamonds!")
    setup()
    new_gem()
    prev_tick = time.time()
    glutDisplayFunc(show)
    glutIdleFunc(tick)
    glutSpecialFunc(arrow_pressed)
    glutKeyboardFunc(key_pressed)
    glutMouseFunc(click_handler)
    glutMainLoop()


if __name__ == "__main__":
    run()
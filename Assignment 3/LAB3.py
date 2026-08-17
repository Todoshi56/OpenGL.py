from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time

# ---------------------------------------------------------------- Constants
WIN_W, WIN_H = 1000, 800

fovY = 120                      # Field of view
GRID_LENGTH = 600               # Floor spans -GRID_LENGTH .. +GRID_LENGTH
TILES = 16                      # Tiles per side (grid is built in a loop, not hardcoded)
TILE = (2.0 * GRID_LENGTH) / TILES
WALL_HEIGHT = 100

PLAYER_SPEED = 220.0            # units / second
PLAYER_TURN = 120.0             # degrees / second
GUN_REACH = 110.0               # distance from player centre to muzzle
GUN_Z = 95.0                    # muzzle height; enemy heads sit at this height too
BULLET_SPEED = 800.0
BULLET_SIZE = 12

ENEMY_COUNT = 5                 # five enemies on the floor at all times
ENEMY_SPEED = 60.0
ENEMY_RADIUS = 42.0             # how near a bullet must pass to count as a hit
ENEMY_TOUCH = 55.0              # how close an enemy gets before it costs a life

CHEAT_SPIN = 100.0              # degrees / second the gun sweeps in cheat mode
CHEAT_AIM_TOLERANCE = 4.0       # degrees; how closely the gun must line up to auto-fire
CHEAT_FIRE_DELAY = 0.22         # seconds between auto shots

MAX_MISSES = 10
START_LIFE = 5

# ---------------------------------------------------------------- Game state
player_x = 0.0
player_y = 0.0
player_angle = 270.0            # degrees; 0 = facing +x, 270 = facing away from the start camera

bullets = []                    # each bullet: {'x','y','z','dx','dy'}
enemies = []                    # each enemy:  {'x','y','phase'}

life = START_LIFE
score = 0
bullets_missed = 0
game_over = False

cheat_mode = False
cheat_vision = False
first_person = False
cheat_fire_timer = 0.0
fp_view_angle = 270.0           # heading the first-person camera currently uses

# Camera orbits the origin; arrow keys drive it
camera_angle = 90.0             # degrees
camera_radius = 550.0
camera_height = 350.0           # low enough that the floor runs off the bottom edge

game_time = 0.0                 # accumulated seconds, drives the enemy pulsation
last_time = time.time()

quadric = None                  # one reusable quadric for every sphere / cylinder


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()

    # Set up an orthographic projection that matches window coordinates
    gluOrtho2D(0, 1000, 0, 800)  # left, right, bottom, top

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    # Draw text at (x, y) in screen coordinates
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    # Restore original projection and modelview matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


# ---------------------------------------------------------------- Drawing
def draw_floor():
    """
    Builds the chequered floor with two nested loops so the pattern is generated
    dynamically from TILES / TILE instead of being hardcoded quad by quad.
    """
    glBegin(GL_QUADS)
    for i in range(TILES):
        for j in range(TILES):
            if (i + j) % 2 == 0:
                glColor3f(1, 1, 1)
            else:
                glColor3f(0.7, 0.5, 0.95)
            x = -GRID_LENGTH + i * TILE
            y = -GRID_LENGTH + j * TILE
            glVertex3f(x, y, 0)
            glVertex3f(x + TILE, y, 0)
            glVertex3f(x + TILE, y + TILE, 0)
            glVertex3f(x, y + TILE, 0)
    glEnd()


def draw_walls():
    """
    Four vertical boundaries around the floor. From the starting camera the
    player looks towards -y, so this puts blue on the left, cyan straight
    ahead and green on the right, matching the screenshots in the brief.
    """
    g = GRID_LENGTH
    h = WALL_HEIGHT
    glBegin(GL_QUADS)

    glColor3f(0, 1, 1)                   # cyan  - wall the player faces (-y)
    glVertex3f(-g, -g, 0)
    glVertex3f(g, -g, 0)
    glVertex3f(g, -g, h)
    glVertex3f(-g, -g, h)

    glColor3f(1, 1, 1)                   # white - wall behind the player (+y)
    glVertex3f(-g, g, 0)
    glVertex3f(g, g, 0)
    glVertex3f(g, g, h)
    glVertex3f(-g, g, h)

    glColor3f(0, 0, 1)                   # blue  - wall on the player's left (+x)
    glVertex3f(g, -g, 0)
    glVertex3f(g, g, 0)
    glVertex3f(g, g, h)
    glVertex3f(g, -g, h)

    glColor3f(0, 1, 0)                   # green - wall on the player's right (-x)
    glVertex3f(-g, -g, 0)
    glVertex3f(-g, g, 0)
    glVertex3f(-g, g, h)
    glVertex3f(-g, -g, h)

    glEnd()


def draw_player():
    """
    Player is built from primitives: cylinder legs, a cuboid torso (scaled cube),
    cylinder arms, a sphere head and a cylinder gun barrel pointing along local +x.
    """
    glPushMatrix()
    glTranslatef(player_x, player_y, 0)
    glRotatef(player_angle, 0, 0, 1)

    if game_over:
        # Player topples onto its side when the game ends. Falling sideways
        # rather than forwards keeps the whole body readable from the default
        # camera, and the lift stops it sinking half way through the grid.
        glTranslatef(0, 0, 25)
        glRotatef(90, 1, 0, 0)

    # Legs: two tapered cylinders, tilted so the feet sit wider than the hips
    glColor3f(0.1, 0.15, 0.8)
    glPushMatrix()
    glTranslatef(0, -16, 0)
    glRotatef(-8, 1, 0, 0)
    gluCylinder(quadric, 13, 10, 60, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 16, 0)
    glRotatef(8, 1, 0, 0)
    gluCylinder(quadric, 13, 10, 60, 10, 10)
    glPopMatrix()

    # Torso: a 30 x 60 x 60 cuboid made from a scaled cube
    glColor3f(0.2, 0.5, 0.3)
    glPushMatrix()
    glTranslatef(0, 0, 90)
    glScalef(0.5, 1.0, 1.0)
    glutSolidCube(60)
    glPopMatrix()

    # Arms: cylinders reaching forward on either side of the gun
    glColor3f(0.85, 0.85, 0.85)
    glPushMatrix()
    glTranslatef(0, -16, 105)
    glRotatef(90, 0, 1, 0)
    gluCylinder(quadric, 9, 9, 65, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 16, 105)
    glRotatef(90, 0, 1, 0)
    gluCylinder(quadric, 9, 9, 65, 10, 10)
    glPopMatrix()

    # Head
    glColor3f(0, 0, 0)
    glPushMatrix()
    glTranslatef(0, 0, 140)
    gluSphere(quadric, 20, 12, 12)
    glPopMatrix()

    # Gun barrel: long and thin, reaching past the hands to GUN_REACH
    glColor3f(0.5, 0.5, 0.5)
    glPushMatrix()
    glTranslatef(15, 0, GUN_Z)
    glRotatef(90, 0, 1, 0)
    gluCylinder(quadric, 6, 6, 95, 12, 12)
    glPopMatrix()

    glPopMatrix()


def draw_enemy(e):
    """Enemy: a big body sphere plus a small head sphere, pulsating over time."""
    s = 1.0 + 0.18 * math.sin(game_time * 3.0 + e['phase'])

    glPushMatrix()
    glTranslatef(e['x'], e['y'], 0)
    glScalef(s, s, s)

    glColor3f(0.85, 0.1, 0.1)
    glPushMatrix()
    glTranslatef(0, 0, 35)
    gluSphere(quadric, 35, 12, 12)
    glPopMatrix()

    # The head sits at GUN_Z so bullets visibly pass through the enemy
    glColor3f(0, 0, 0)
    glPushMatrix()
    glTranslatef(0, 0, 86)
    gluSphere(quadric, 16, 10, 10)
    glPopMatrix()

    glPopMatrix()


def draw_bullet(b):
    glColor3f(1.0, 0.85, 0.15)
    glPushMatrix()
    glTranslatef(b['x'], b['y'], b['z'])
    glutSolidCube(BULLET_SIZE)
    glPopMatrix()


# ---------------------------------------------------------------- Game logic
def spawn_enemy():
    """Returns a fresh enemy placed well away from the player."""
    limit = GRID_LENGTH - 80
    while True:
        ex = random.uniform(-limit, limit)
        ey = random.uniform(-limit, limit)
        if (ex - player_x) ** 2 + (ey - player_y) ** 2 > 350 ** 2:
            return {'x': ex, 'y': ey, 'phase': random.uniform(0, 6.28)}


def reset_game():
    global player_x, player_y, player_angle, bullets, enemies
    global life, score, bullets_missed, game_over
    global cheat_mode, cheat_vision, first_person, cheat_fire_timer, fp_view_angle
    global camera_angle, camera_height, game_time

    player_x = 0.0
    player_y = 0.0
    player_angle = 270.0
    fp_view_angle = 270.0
    bullets = []
    life = START_LIFE
    score = 0
    bullets_missed = 0
    game_over = False
    cheat_mode = False
    cheat_vision = False
    first_person = False
    cheat_fire_timer = 0.0
    camera_angle = 90.0
    camera_height = 350.0
    game_time = 0.0
    # Five enemies, refilled the moment one is shot, so the count never drops
    enemies = [spawn_enemy() for _ in range(ENEMY_COUNT)]
    print("Game restarted. Life: %d, Score: 0, Bullets Missed: 0" % START_LIFE)


def fire_bullet():
    """Spawns a bullet at the muzzle, travelling along the direction the gun points."""
    a = math.radians(player_angle)
    dx, dy = math.cos(a), math.sin(a)
    bullets.append({'x': player_x + dx * GUN_REACH,
                    'y': player_y + dy * GUN_REACH,
                    'z': GUN_Z,
                    'dx': dx,
                    'dy': dy})


def enemy_in_line_of_sight():
    """True when any enemy sits within CHEAT_AIM_TOLERANCE degrees of the gun direction."""
    for e in enemies:
        target = math.degrees(math.atan2(e['y'] - player_y, e['x'] - player_x))
        diff = (target - player_angle + 180.0) % 360.0 - 180.0
        if abs(diff) <= CHEAT_AIM_TOLERANCE:
            return True
    return False


def move_player(step):
    """Moves the player along its facing direction, clamped inside the grid."""
    global player_x, player_y
    a = math.radians(player_angle)
    limit = GRID_LENGTH - 40
    player_x = max(-limit, min(limit, player_x + math.cos(a) * step))
    player_y = max(-limit, min(limit, player_y + math.sin(a) * step))


def update_bullets(dt):
    global bullets, bullets_missed, score

    surviving = []
    for b in bullets:
        b['x'] += b['dx'] * BULLET_SPEED * dt
        b['y'] += b['dy'] * BULLET_SPEED * dt

        # Bullet left the arena -> counted as a miss
        if abs(b['x']) > GRID_LENGTH or abs(b['y']) > GRID_LENGTH:
            bullets_missed += 1
            print("Bullet missed:", bullets_missed)
            continue

        # Bullet hit an enemy -> score up, that enemy respawns elsewhere so the
        # count on the floor stays at ENEMY_COUNT
        hit = False
        for i in range(len(enemies)):
            e = enemies[i]
            if (b['x'] - e['x']) ** 2 + (b['y'] - e['y']) ** 2 < ENEMY_RADIUS ** 2:
                enemies[i] = spawn_enemy()
                score += 1
                print("Score:", score)
                hit = True
                break

        if not hit:
            surviving.append(b)

    bullets = surviving


def update_enemies(dt):
    global life

    for i in range(len(enemies)):
        e = enemies[i]
        dx = player_x - e['x']
        dy = player_y - e['y']
        dist = math.sqrt(dx * dx + dy * dy)

        if dist < ENEMY_TOUCH:
            # Enemy reached the player
            life -= 1
            print("Player hit! Remaining life:", life)
            enemies[i] = spawn_enemy()
        elif dist > 0.0:
            e['x'] += (dx / dist) * ENEMY_SPEED * dt
            e['y'] += (dy / dist) * ENEMY_SPEED * dt


# ---------------------------------------------------------------- Input
def keyboardListener(key, x, y):
    """
    Handles keyboard inputs for player movement, gun rotation, camera updates, and cheat mode toggles.
    """
    global player_angle, cheat_mode, cheat_vision

    # Reset the game if R key is pressed
    if key == b'r' or key == b'R':
        reset_game()
        return

    if game_over:
        return

    # Move forward (W key)
    if key == b'w' or key == b'W':
        move_player(PLAYER_SPEED * 0.06)

    # Move backward (S key)
    if key == b's' or key == b'S':
        move_player(-PLAYER_SPEED * 0.06)

    # Rotate gun left (A key)
    if key == b'a' or key == b'A':
        player_angle = (player_angle + PLAYER_TURN * 0.05) % 360.0

    # Rotate gun right (D key)
    if key == b'd' or key == b'D':
        player_angle = (player_angle - PLAYER_TURN * 0.05) % 360.0

    # Toggle cheat mode (C key)
    if key == b'c' or key == b'C':
        cheat_mode = not cheat_mode
        print("Cheat mode:", "ON" if cheat_mode else "OFF")

    # Toggle cheat vision (V key) - only has an effect in cheat mode, and is
    # only visible once the right mouse button has switched to first person
    if key == b'v' or key == b'V':
        cheat_vision = not cheat_vision
        print("Automatic gun following:", "ON" if cheat_vision else "OFF")


def specialKeyListener(key, x, y):
    """
    Handles special key inputs (arrow keys) for adjusting the camera angle and height.
    """
    global camera_angle, camera_height

    # Move camera up (UP arrow key)
    if key == GLUT_KEY_UP:
        camera_height = min(900.0, camera_height + 15.0)
    # Move camera down (DOWN arrow key)s
    if key == GLUT_KEY_DOWN:
        camera_height = max(120.0, camera_height - 15.0)

    # moving camera left (LEFT arrow key)
    if key == GLUT_KEY_LEFT:
        camera_angle = (camera_angle - 3.0) % 360.0

    # moving camera right (RIGHT arrow key)
    if key == GLUT_KEY_RIGHT:
        camera_angle = (camera_angle + 3.0) % 360.0


def mouseListener(button, state, x, y):
    """
    Handles mouse inputs for firing bullets (left click) and toggling camera mode (right click).
    """
    global first_person

    # Left mouse button fires a bullet
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if not game_over:
            fire_bullet()

    # Right mouse button toggles camera tracking mode
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        first_person = not first_person
        print("Camera:", "first person" if first_person else "third person")

# ---------------------------------------------------------------- Camera
def update_view_angle():
    """
    Decides the heading the first-person camera uses.

    Outside cheat mode the camera simply follows the gun. Once cheat mode is
    spinning the gun, the camera only keeps following it while cheat vision (V)
    is switched on - otherwise the view stays where it was and the gun sweeps
    around independently.
    """
    global fp_view_angle
    if (not cheat_mode) or cheat_vision:
        fp_view_angle = player_angle


def camera_eye():
    """
    World position of the camera. First-person sits just behind the muzzle,
    third-person orbits the whole floor at the height set by the arrow keys.
    """
    if first_person:
        # Sits out past the hands so the arms do not fill the screen; only the
        # last stretch of barrel stays in view, the way a gun sight should
        a = math.radians(fp_view_angle)
        return (player_x + math.cos(a) * 90.0,
                player_y + math.sin(a) * 90.0,
                128.0)
    a = math.radians(camera_angle)
    return (camera_radius * math.cos(a), camera_radius * math.sin(a), camera_height)


def setupCamera():
    """
    Configures the camera's projection and view settings.
    Uses a perspective projection and positions the camera to look at the target.
    """
    glMatrixMode(GL_PROJECTION)  # Switch to projection matrix mode
    glLoadIdentity()  # Reset the projection matrix
    # Set up a perspective projection (field of view, aspect ratio, near clip, far clip)
    gluPerspective(fovY, 1.25, 0.1, 2500)
    glMatrixMode(GL_MODELVIEW)  # Switch to model-view matrix mode
    glLoadIdentity()  # Reset the model-view matrix

    ex, ey, ez = camera_eye()
    if first_person:
        # Looks straight down the barrel
        a = math.radians(fp_view_angle)
        gluLookAt(ex, ey, ez,
                  ex + math.cos(a) * 200.0, ey + math.sin(a) * 200.0, ez - 20.0,
                  0, 0, 1)
    else:
        gluLookAt(ex, ey, ez,
                  0, 0, 0,   # Look-at target
                  0, 0, 1)   # Up vector (z-axis)


# ---------------------------------------------------------------- Loop
def idle():
    """
    Idle function that runs continuously:
    - Advances the simulation using the elapsed time.
    - Triggers screen redraw for real-time updates.
    """
    global last_time, game_time, player_angle, cheat_fire_timer, game_over

    now = time.time()
    dt = now - last_time
    last_time = now
    if dt > 0.05:
        dt = 0.05  # avoid huge jumps when the window was frozen

    if not game_over:
        game_time += dt

        if cheat_mode:
            # The gun sweeps a full 360 degrees and fires whenever a target lines up
            player_angle = (player_angle + CHEAT_SPIN * dt) % 360.0
            cheat_fire_timer -= dt
            if cheat_fire_timer <= 0.0 and enemy_in_line_of_sight():
                fire_bullet()
                cheat_fire_timer = CHEAT_FIRE_DELAY

        update_bullets(dt)
        update_enemies(dt)
        update_view_angle()

        if life <= 0 or bullets_missed >= MAX_MISSES:
            game_over = True
            print("Game Over! Final score:", score)

    # Ensure the screen updates with the latest changes
    glutPostRedisplay()


def showScreen():
    """
    Display function to render the game scene:
    - Clears the screen and sets up the camera.
    - Draws everything of the screen
    """
    # Clear color and depth buffers
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()  # Reset modelview matrix
    glViewport(0, 0, WIN_W, WIN_H)  # Set viewport size

    setupCamera()  # Configure camera perspective

    draw_floor()
    draw_walls()

    # The template gives us no depth testing, so everything that moves is
    # painted far-to-near. That stops the player from being drawn on top of an
    # enemy that is actually standing in front of it.
    ex, ey, _ = camera_eye()
    movers = [((player_x - ex) ** 2 + (player_y - ey) ** 2, draw_player)]
    for e in enemies:
        movers.append(((e['x'] - ex) ** 2 + (e['y'] - ey) ** 2,
                       lambda e=e: draw_enemy(e)))
    for b in bullets:
        movers.append(((b['x'] - ex) ** 2 + (b['y'] - ey) ** 2,
                       lambda b=b: draw_bullet(b)))

    movers.sort(key=lambda item: item[0], reverse=True)
    for _, draw in movers:
        draw()

    # Display game info text at a fixed screen position
    if game_over:
        draw_text(10, 770, "Game is Over. Your score is %d." % score)
        draw_text(10, 740, "Press R to restart the game.")
    else:
        draw_text(10, 770, "Player Life Remaining: %d" % life)
        draw_text(10, 740, "Game Score: %d" % score)
        draw_text(10, 710, "Player Bullet Missed: %d" % bullets_missed)
        if cheat_mode:
            draw_text(10, 680, "Cheat Mode: ON" +
                      ("  |  Gun Following: ON" if cheat_vision else ""))

    # Swap buffers for smooth rendering (double buffering)
    glutSwapBuffers()


# Main function to set up OpenGL window and loop
def main():
    global quadric, last_time

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  # Double buffering, RGB color, depth test
    glutInitWindowSize(WIN_W, WIN_H)  # Window size
    glutInitWindowPosition(0, 0)  # Window position
    wind = glutCreateWindow(b"3D OpenGL Assignment 3 - Bullet Frenzy")  # Create the window

    quadric = gluNewQuadric()
    reset_game()
    last_time = time.time()

    glutDisplayFunc(showScreen)  # Register display function
    glutKeyboardFunc(keyboardListener)  # Register keyboard listener
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)  # Register the idle function to move the bullet automatically

    glutMainLoop()  # Enter the GLUT main loop


if __name__ == "__main__":
    main()

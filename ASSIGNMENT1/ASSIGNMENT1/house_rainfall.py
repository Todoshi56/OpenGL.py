


from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random

WINDOW_WIDTH, WINDOW_HEIGHT = 800, 800


RAIN_COUNT     = 180                 
RAIN_FALL_SPEED = 4.0                    
RAIN_SLANT      = 0.0                    
RAIN_SLANT_STEP = 0.4                    
RAIN_SLANT_LIMIT = 6.0                   
STREAK_LENGTH   = 12                     


BG_LEVEL  = 0.0
BG_TARGET = 0.0
BG_STEP   = 0.02


random.seed(7)
raindrops = [
    [random.uniform(-290, 290), random.uniform(-140, 290)]
    for _ in range(RAIN_COUNT)
]

def draw_rectangle(left, bottom, right, top):
    glBegin(GL_LINES)
    glVertex2f(left, bottom);  glVertex2f(right, bottom)   
    glVertex2f(right, bottom); glVertex2f(right, top)     
    glVertex2f(right, top);    glVertex2f(left, top)       
    glVertex2f(left, top);     glVertex2f(left, bottom)    
    glEnd()


def draw_line(x1, y1, x2, y2):
    glBegin(GL_LINES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glEnd()


def draw_triangle(x1, y1, x2, y2, x3, y3):
    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)
    glEnd()



def draw_ground():
    glColor3f(0.25, 0.65, 0.20)
    glBegin(GL_TRIANGLES)
    glVertex2f(-300, -300)
    glVertex2f( 300, -300)
    glVertex2f( 300, -150)
 
    glVertex2f(-300, -300)
    glVertex2f( 300, -150)
    glVertex2f(-300, -150)
    glEnd()


def draw_house_body():

    glColor3f(1.0, 0.55, 0.10)
    glBegin(GL_TRIANGLES)

    glVertex2f(-120, -150)
    glVertex2f( 120, -150)
    glVertex2f( 120,  60)

    glVertex2f(-120, -150)
    glVertex2f( 120,  60)
    glVertex2f(-120,  60)
    glEnd()


def draw_roof():

    glColor3f(0.85, 0.25, 0.20)
    draw_triangle(-140, 60, 140, 60, 0, 180)

def draw_door():

    glColor3f(1.0, 0.0, 0.0)
    glBegin(GL_TRIANGLES)
    
    glVertex2f(-26, -150)
    glVertex2f( 26, -150)
    glVertex2f( 26,  -41)

    glVertex2f(-26, -150)
    glVertex2f( 26,  -41)
    glVertex2f(-26,  -41)
    glEnd()

    glPointSize(12)
    glColor3f(1.0, 0.85, 0.0)
    glBegin(GL_POINTS)
    glVertex2f(15, -95)
    glEnd()


def draw_windows():

    r = 0.10 + (0.55 - 0.10) * BG_LEVEL
    g = 0.12 + (0.75 - 0.12) * BG_LEVEL
    b = 0.20 + (0.95 - 0.20) * BG_LEVEL
    glColor3f(r, g, b)
    glBegin(GL_TRIANGLES)

    glVertex2f(-95, -60); glVertex2f(-45, -60); glVertex2f(-45, -10)
    glVertex2f(-95, -60); glVertex2f(-45, -10); glVertex2f(-95, -10)

    glVertex2f( 45, -60); glVertex2f( 95, -60); glVertex2f( 95, -10)
    glVertex2f( 45, -60); glVertex2f( 95, -10); glVertex2f( 45, -10)
    glEnd()

 
    bar = 1.0 - BG_LEVEL * 0.9
    glColor3f(bar, bar, bar)
    glLineWidth(2)

  
    draw_rectangle(-95, -60, -45, -10)
    draw_line(-70, -60, -70, -10)
    draw_line(-95, -35, -45, -35)


    draw_rectangle(45, -60, 95, -10)
    draw_line(70, -60, 70, -10)
    draw_line(45, -35, 95, -35)


def draw_raindrops():

    r = 0.75 + (0.10 - 0.75) * BG_LEVEL
    g = 0.85 + (0.20 - 0.85) * BG_LEVEL
    b = 1.00 + (0.55 - 1.00) * BG_LEVEL
    glColor3f(r, g, b)
    glLineWidth(1)
    glBegin(GL_LINES)
    for (x, y) in raindrops:
        glVertex2f(x, y)
        glVertex2f(x - RAIN_SLANT, y + STREAK_LENGTH)
    glEnd()

def animate():
    global BG_LEVEL


    for drop in raindrops:
        drop[0] += RAIN_SLANT
        drop[1] -= RAIN_FALL_SPEED

        if drop[1] < -150:
            drop[1] = random.uniform(200, 300)
            drop[0] = random.uniform(-290, 290)
        if drop[0] < -300:
            drop[0] = 300
        elif drop[0] > 300:
            drop[0] = -300


    if BG_LEVEL < BG_TARGET:
        BG_LEVEL = min(BG_TARGET, BG_LEVEL + BG_STEP)
    elif BG_LEVEL > BG_TARGET:
        BG_LEVEL = max(BG_TARGET, BG_LEVEL - BG_STEP)

    glutPostRedisplay()



def special_key_listener(key, x, y):
    global RAIN_SLANT
    if key == GLUT_KEY_LEFT:
        RAIN_SLANT = max(-RAIN_SLANT_LIMIT, RAIN_SLANT - RAIN_SLANT_STEP)
    elif key == GLUT_KEY_RIGHT:
        RAIN_SLANT = min( RAIN_SLANT_LIMIT, RAIN_SLANT + RAIN_SLANT_STEP)


def keyboard_listener(key, x, y):
    global BG_TARGET
    if key in (b'd', b'D'):
        BG_TARGET = 1.0
    elif key in (b'n', b'N'):
        BG_TARGET = 0.0



def setup_projection():
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-300, 300, -300, 300, 0, 1)
    glMatrixMode(GL_MODELVIEW)



def display():
    r = 0.10 + (0.55 - 0.10) * BG_LEVEL
    g = 0.12 + (0.75 - 0.12) * BG_LEVEL
    b = 0.20 + (0.95 - 0.20) * BG_LEVEL
    glClearColor(r, g, b, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()

    draw_ground()
    draw_roof()
    draw_house_body()
    draw_door()
    draw_windows()
    draw_raindrops()

    glutSwapBuffers()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 50)
    glutCreateWindow(b"Task 1 - House in Rainfall")
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutSpecialFunc(special_key_listener)  
    glutKeyboardFunc(keyboard_listener)    
    glutMainLoop()


if __name__ == "__main__":
    main()

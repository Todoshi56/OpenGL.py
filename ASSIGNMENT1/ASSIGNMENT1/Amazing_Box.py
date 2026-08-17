from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random



w, h = 640, 640


box_l, box_r = -270, 270
box_b, box_t = -270, 270


speed     = 0.8        
step      = 0.15        
min_speed = 0.10        
size      = 7           

blink  = False          
freeze = False          


blink_count  = 0
blink_show   = True
BLINK_FRAMES = 30       


pts = []



def convert_coordinate(x, y):
    a = x - (w / 2)
    b = (h / 2) - y
    return a, b



def add_pt(x, y):
    if not (box_l < x < box_r and box_b < y < box_t):
        return
    dx = random.choice([-1, 1])
    dy = random.choice([-1, 1])
    r = random.random()
    g = random.random()
    b = random.random()
    if r + g + b < 0.7:
        r = r + 0.35
        g = g + 0.35
        b = b + 0.35
    pts.append([x, y, dx, dy, r, g, b])



def draw_box():
    glColor3f(1.0, 1.0, 1.0)
    glLineWidth(2)
    glBegin(GL_LINES)
    glVertex2f(box_l, box_b); glVertex2f(box_r, box_b)
    glVertex2f(box_r, box_b); glVertex2f(box_r, box_t)
    glVertex2f(box_r, box_t); glVertex2f(box_l, box_t)
    glVertex2f(box_l, box_t); glVertex2f(box_l, box_b)
    glEnd()


def draw_pts():
    glPointSize(size)
    glBegin(GL_POINTS)
    for p in pts:
        if blink and not blink_show:
            glColor3f(0.0, 0.0, 0.0)    
        else:
            glColor3f(p[4], p[5], p[6])
        glVertex2f(p[0], p[1])
    glEnd()



def animate():
    global blink_count, blink_show

    if freeze:                          
        return


    for p in pts:
        p[0] = p[0] + p[2] * speed
        p[1] = p[1] + p[3] * speed

    
        if p[0] <= box_l:
            p[0] = box_l
            p[2] = -p[2]
        elif p[0] >= box_r:
            p[0] = box_r
            p[2] = -p[2]

   
        if p[1] <= box_b:
            p[1] = box_b
            p[3] = -p[3]
        elif p[1] >= box_t:
            p[1] = box_t
            p[3] = -p[3]

  
    if blink:
        blink_count = blink_count + 1
        if blink_count >= BLINK_FRAMES:
            blink_count = 0
            blink_show = not blink_show
    else:
        blink_show = True               

    glutPostRedisplay()


# ---- input handlers ----
def mouse_listener(button, state, x, y):
    if freeze:                           
        return

    global blink
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        gx, gy = convert_coordinate(x, y)
        add_pt(gx, gy)
    elif button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        blink = not blink


def special_key_listener(key, x, y):
    if freeze:                           
        return

    global speed
    if key == GLUT_KEY_UP:
        speed = speed + step
    elif key == GLUT_KEY_DOWN:
        speed = speed - step
        if speed < min_speed:
            speed = min_speed


def keyboard_listener(key, x, y):
   
    global freeze
    if key == b' ':
        freeze = not freeze
        if not freeze:
            glutPostRedisplay()



def setup_projection():
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-320, 320, -320, 320, 0, 1)
    glMatrixMode(GL_MODELVIEW)


def display():
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()

    draw_box()
    draw_pts()

    glutSwapBuffers()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
    glutInitWindowSize(w, h)
    glutInitWindowPosition(120, 60)
    glutCreateWindow(b"Amazing Box")
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutMouseFunc(mouse_listener)
    glutSpecialFunc(special_key_listener)
    glutKeyboardFunc(keyboard_listener)
    glutMainLoop()


if __name__ == "__main__":
    main()

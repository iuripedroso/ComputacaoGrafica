from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random

WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600

player_x = 0
player_y = -0.8
player_width = 0.2
player_height = 0.05

fruit_x = 0
fruit_y = 0.8
fruit_size = 0.05
speed = 0.01

score = 0


def draw_rect(x, y, w, h):
    glBegin(GL_QUADS)
    glVertex2f(x - w, y - h)
    glVertex2f(x + w, y - h)
    glVertex2f(x + w, y + h)
    glVertex2f(x - w, y + h)
    glEnd()


def display():
    global fruit_y, fruit_x, score

    glClear(GL_COLOR_BUFFER_BIT)

    # Player (barra)
    glColor3f(0.2, 0.7, 1.0)
    draw_rect(player_x, player_y, player_width, player_height)

    # Fruit
    glColor3f(1.0, 0.3, 0.3)
    draw_rect(fruit_x, fruit_y, fruit_size, fruit_size)

    # Movimento da fruta
    fruit_y -= speed

    # Checa colisão simples
    if (abs(fruit_x - player_x) < player_width and
        abs(fruit_y - player_y) < player_height):
        score += 1
        print("Pegou! Pontos:", score)
        reset_fruit()

    # Fruta passou da tela
    if fruit_y < -1.2:
        print("Perdeu! Pontos:", score)
        reset_fruit()

    glutSwapBuffers()


def reset_fruit():
    global fruit_y, fruit_x
    fruit_y = 0.9
    fruit_x = random.uniform(-0.9, 0.9)


def keyboard(key, x, y):
    global player_x
    key = key.decode("utf-8")

    if key == 'a':
        player_x -= 0.1
    elif key == 'd':
        player_x += 0.1

    # limita nas bordas
    player_x = max(-0.9, min(0.9, player_x))


def update(value):
    glutPostRedisplay()
    glutTimerFunc(16, update, 0)  # ~60 FPS


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutCreateWindow(b"Catch & Drop - OpenGL")

    glClearColor(0, 0, 0, 1)
    gluOrtho2D(-1, 1, -1, 1)

    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard)
    glutTimerFunc(0, update, 0)

    reset_fruit()

    glutMainLoop()


if __name__ == "__main__":
    main()

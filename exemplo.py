from OpenGL.GL import *
from OpenGL.GLUT import *

textura = 0

def criaTextura():
    global textura
    img = cv2.imread('gato_poser.jpg')
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img =  cv2.flip(img, 0)
    height, width, _= img.shape
    img_data = img.tobytes()

def display():
    # Limpa todos os pixels da tela
    glClear(GL_COLOR_BUFFER_BIT)

    # Desenha um polígono branco (retângulo)
    glBegin(GL_POLYGON)
    glVertex3f(0.25, 0.25, 0.00)
    glVertex3f(0.75, 0.25, 0.00)
    glVertex3f(0.75, 0.75, 0.00)
    glVertex3f(0.25, 0.75, 0.00)
    glEnd()

    # Troca buffers - double-buffering
    glutSwapBuffers()

def init():
    # Define a cor de fundo preta
    glClearColor(0.0, 0.0, 0.0, 1.0)

    # Inicializa as matrizes do OpenGL
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, 1.0, 0.0, 1.0, -1.0, 1.0)
    glMatrixMode(GL_MODELVIEW)

    glEnable(GL_TEXTURE2D) 
    criaTextura()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(250, 250)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Hello world!")
    init()
    glutDisplayFunc(display)

    glutMainLoop()

if __name__ == "__main__":
    main()
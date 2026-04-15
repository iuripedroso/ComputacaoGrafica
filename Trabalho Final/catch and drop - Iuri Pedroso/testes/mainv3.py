"""
Catch & Drop 3D - PyOpenGL (fixes + room textures + ESC -> menu)
Dependências:
pip install PyOpenGL PyOpenGL_accelerate Pillow
"""

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
from PIL import Image, ImageDraw, ImageFont
import random
import time
import sys
from PIL import Image
import OpenGL.GL as gl

def load_texture(path):
    img = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM)
    img_data = img.convert("RGB").tobytes()

    tex_id = gl.glGenTextures(1)
    gl.glBindTexture(gl.GL_TEXTURE_2D, tex_id)

    gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_S, gl.GL_REPEAT)
    gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_T, gl.GL_REPEAT)
    gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR)
    gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MAG_FILTER, gl.GL_LINEAR)

    gl.glTexImage2D(
        gl.GL_TEXTURE_2D,
        0,
        gl.GL_RGB,
        img.width,
        img.height,
        0,
        gl.GL_RGB,
        gl.GL_UNSIGNED_BYTE,
        img_data
    )

    return tex_id


# ---------- Config ----------
WINDOW_W, WINDOW_H = 800, 700
GRID_ROWS = 8
GRID_COLS = 5
CELL_SIZE = 0.4  # espaço entre colunas
TOP_Y = 1.6
LEFT_X = - (GRID_COLS - 1) * CELL_SIZE / 2.0
SPAWN_INTERVAL_MS = 900  # intervalo entre spawn de itens (milissegundos)
FALL_TIME_MS = 700  # tempo para item descer uma linha
ITEM_TYPES = ["star", "heart", "diamond"]  # tipos de itens (cores/texturas diferentes)

# ---------- Estado do Jogo ----------
collector_col = GRID_COLS // 2
score = 0
target_mode = None   # 'count' or 'specific'
target_value = 10
target_item_type = None
game_running = False
paused = False

# Items: cada item = dict {row:int, col:int, type:str, last_move_time:ms}
items = []

# Camera state
cam_angle = 180.0
cam_dist = 6.0
cam_elev = 10.0

# Timing
last_spawn_time = 0
last_update_time = 0

# Textures
tex_ids = {}

# Room/world dimensions (for textured room)
WORLD_W = 40.0  # Largura (eixo X)
WORLD_D = 40.0  # Profundidade (eixo Z)
WORLD_H = 20.0  # Altura (eixo Y)

# Menu
menu_state = 'main'  # 'main', 'specific_type', 'specific_amount', 'running'
menu_choice = 0  # main menu index
menu_choices = ["Coletar N itens (contagem)", "Coletar N de um tipo específico"]

# submenu type selection
menu_type_choice = 0  # index into ITEM_TYPES
# submenu amount selection (list of possible targets)
amount_options = [3, 5, 10, 15, 20]
menu_amount_choice = 2  # default -> amount_options[2] == 10

# Fonts (for PIL-made textures)
try:
    FONT = ImageFont.truetype("arial.ttf", 24)
except Exception:
    FONT = None

# collected specific counter
collected_specific = 0

# ---------- Utilities ----------
def millis():
    return int(time.time() * 1000)

# ---------- Texture helpers ----------
def create_color_texture_image(color, size=(128,128), text=None):
    # returns PIL image (RGB or RGBA)
    img = Image.new("RGBA", size, (int(color[0]*255), int(color[1]*255), int(color[2]*255), 255))
    draw = ImageDraw.Draw(img)
    if text:
        txt = str(text)
        # choose font
        try:
            font = FONT if FONT else ImageFont.load_default()
        except Exception:
            font = ImageFont.load_default()
        # measure text using textbbox (Pillow modern)
        bbox = draw.textbbox((0,0), txt, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        draw.text(((size[0]-w)/2, (size[1]-h)/2), txt, font=font, fill=(255,255,255,255))
    # add simple shading border
    for i in range(6):
        draw.rectangle([i, i, size[0]-i-1, size[1]-i-1], outline=(0,0,0, int(6)))
    return img

def load_texture_from_image(img):
    data = img.tobytes("raw", "RGBA", 0, -1)
    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)
    glPixelStorei(GL_UNPACK_ALIGNMENT,1)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, img.width, img.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, data)
    glGenerateMipmap(GL_TEXTURE_2D)
    return tex

def make_textures():
    global tex_ids
    tex_ids = {}

    # ground texture
    ground_img = create_color_texture_image((0.15, 0.55, 0.15), (512,512), text="GRASS")
    tex_ids['ground'] = load_texture_from_image(ground_img)

    # ceiling texture
    ceiling_img = create_color_texture_image((0.6, 0.6, 0.6), (512,512), text="CEILING")
    tex_ids['ceiling'] = load_texture_from_image(ceiling_img)

    # wall texture
    wall_img = create_color_texture_image((0.4, 0.4, 0.45), (512,512), text="WALL")
    tex_ids['wall'] = load_texture_from_image(wall_img)

    # item textures
    colors = {
        "star": (1.0, 0.85, 0.2),
        "heart": (1.0, 0.2, 0.4),
        "diamond": (0.2, 0.8, 1.0)
    }
    for t in ITEM_TYPES:
        img = create_color_texture_image(colors[t], (256,256), text=t[0].upper())
        tex_ids[t] = load_texture_from_image(img)

    # collector texture
    col_img = create_color_texture_image((0.6,0.4,1.0), (256,256), text="C")
    tex_ids['collector'] = load_texture_from_image(col_img)

    # ---- NOVA TEXTURA DO CENÁRIO ----
    try:
        tex_ids['cenario'] = load_texture("imgs/cenario.jpg")
        print("Textura 'cenario' carregada com sucesso!")
    except Exception as e:
        print("ERRO ao carregar textura 'cenario':", e)


# ---------- Grid coordinates ----------
def grid_to_world(col, row):
    x = LEFT_X + col * CELL_SIZE
    # Z depth moves toward collector
    z_step = 0.25
    z = - (row * z_step)
    y = TOP_Y - (row * 0.18)
    return x, y, z

# ---------- Game logic ----------
def spawn_item():
    global items
    col = random.randint(0, GRID_COLS - 1)
    for it in items:
        if it['row'] == 0 and it['col'] == col:
            return
    it = {
        'row': 0,
        'col': col,
        'type': random.choice(ITEM_TYPES),
        'last_move_time': millis()
    }
    items.append(it)

def update_items():
    global items, score, game_running
    now = millis()
    for it in list(items):
        if now - it['last_move_time'] >= FALL_TIME_MS:
            it['row'] += 1
            it['last_move_time'] = now
            # went past bottom
            if it['row'] >= GRID_ROWS:
                items.remove(it)
                continue
            if it['row'] == GRID_ROWS - 1 and it['col'] == collector_col:
                collected_type = it['type']
                items.remove(it)
                on_collect(collected_type)

def on_collect(item_type):
    global score, collected_specific, game_running
    score += 1
    if target_mode == 'specific' and item_type == target_item_type:
        collected_specific += 1
    check_game_end()

def check_game_end():
    global game_running
    if target_mode == 'count':
        if score >= target_value:
            game_running = False
            print(f"Objetivo atingido! Score: {score}")
    elif target_mode == 'specific':
        if collected_specific >= target_value:
            game_running = False
            print(f"Objetivo específico atingido! {collected_specific} x {target_item_type}")

# ---------- Rendering helpers ----------
def draw_text_2d(x, y, text, scale=1.0, color=(1,1,1)):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, WINDOW_W, 0, WINDOW_H, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glColor3f(*color)
    glRasterPos2i(int(x), int(y))
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_cube_textured(tex_id, size=0.15):
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    hs = size
    glBegin(GL_QUADS)
    # Front
    glNormal3f(0,0,1)
    glTexCoord2f(0,0); glVertex3f(-hs, -hs, hs)
    glTexCoord2f(1,0); glVertex3f(hs, -hs, hs)
    glTexCoord2f(1,1); glVertex3f(hs, hs, hs)
    glTexCoord2f(0,1); glVertex3f(-hs, hs, hs)
    # Back
    glNormal3f(0,0,-1)
    glTexCoord2f(0,0); glVertex3f(-hs, -hs, -hs)
    glTexCoord2f(1,0); glVertex3f(hs, -hs, -hs)
    glTexCoord2f(1,1); glVertex3f(hs, hs, -hs)
    glTexCoord2f(0,1); glVertex3f(-hs, hs, -hs)
    # Left
    glNormal3f(-1,0,0)
    glTexCoord2f(0,0); glVertex3f(-hs, -hs, -hs)
    glTexCoord2f(1,0); glVertex3f(-hs, -hs, hs)
    glTexCoord2f(1,1); glVertex3f(-hs, hs, hs)
    glTexCoord2f(0,1); glVertex3f(-hs, hs, -hs)
    # Right
    glNormal3f(1,0,0)
    glTexCoord2f(0,0); glVertex3f(hs, -hs, -hs)
    glTexCoord2f(1,0); glVertex3f(hs, -hs, hs)
    glTexCoord2f(1,1); glVertex3f(hs, hs, hs)
    glTexCoord2f(0,1); glVertex3f(hs, hs, -hs)
    # Top
    glNormal3f(0,1,0)
    glTexCoord2f(0,0); glVertex3f(-hs, hs, -hs)
    glTexCoord2f(1,0); glVertex3f(hs, hs, -hs)
    glTexCoord2f(1,1); glVertex3f(hs, hs, hs)
    glTexCoord2f(0,1); glVertex3f(-hs, hs, hs)
    # Bottom
    glNormal3f(0,-1,0)
    glTexCoord2f(0,0); glVertex3f(-hs, -hs, -hs)
    glTexCoord2f(1,0); glVertex3f(hs, -hs, -hs)
    glTexCoord2f(1,1); glVertex3f(hs, -hs, hs)
    glTexCoord2f(0,1); glVertex3f(-hs, -hs, hs)
    glEnd()
    glDisable(GL_TEXTURE_2D)

# ---------- Drawing world ----------
def draw_room():
    glEnable(GL_TEXTURE_2D)

    # Usa a textura do cenário completa
    glBindTexture(GL_TEXTURE_2D, tex_ids['cenario'])

    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE, (1.0,1.0,1.0,1))

    w = WORLD_W / 2   # metade da largura total
    d = WORLD_D / 2   # metade da profundidade total
    h = WORLD_H / 2   # metade da altura
    floor_y = -1.0    # altura do chão (igual seu código anterior)

    # --- CHÃO ---
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    glTexCoord2f(0,0); glVertex3f(-w, floor_y, -d)
    glTexCoord2f(4,0); glVertex3f( w, floor_y, -d)
    glTexCoord2f(4,4); glVertex3f( w, floor_y,  d)
    glTexCoord2f(0,4); glVertex3f(-w, floor_y,  d)
    glEnd()

    # --- TETO ---
    glBegin(GL_QUADS)
    glNormal3f(0, -1, 0)
    glTexCoord2f(0,0); glVertex3f(-w, h, -d)
    glTexCoord2f(4,0); glVertex3f( w, h, -d)
    glTexCoord2f(4,4); glVertex3f( w, h,  d)
    glTexCoord2f(0,4); glVertex3f(-w, h,  d)
    glEnd()

    # --- PAREDE TRASEIRA (z = -d) ---
    glBegin(GL_QUADS)
    glNormal3f(0, 0, 1)
    glTexCoord2f(0,0); glVertex3f(-w, floor_y, -d)
    glTexCoord2f(4,0); glVertex3f( w, floor_y, -d)
    glTexCoord2f(4,4); glVertex3f( w, h, -d)
    glTexCoord2f(0,4); glVertex3f(-w, h, -d)
    glEnd()

    # --- PAREDE FRONTAL (z = d) ---
    glBegin(GL_QUADS)
    glNormal3f(0, 0, -1)
    glTexCoord2f(0,0); glVertex3f(-w, floor_y, d)
    glTexCoord2f(4,0); glVertex3f( w, floor_y, d)
    glTexCoord2f(4,4); glVertex3f( w, h, d)
    glTexCoord2f(0,4); glVertex3f(-w, h, d)
    glEnd()

    # --- PAREDE ESQUERDA (x = -w) ---
    glBegin(GL_QUADS)
    glNormal3f(1, 0, 0)
    glTexCoord2f(0,0); glVertex3f(-w, floor_y, -d)
    glTexCoord2f(4,0); glVertex3f(-w, floor_y,  d)
    glTexCoord2f(4,4); glVertex3f(-w, h,        d)
    glTexCoord2f(0,4); glVertex3f(-w, h,       -d)
    glEnd()

    # --- PAREDE DIREITA (x = w) ---
    glBegin(GL_QUADS)
    glNormal3f(-1, 0, 0)
    glTexCoord2f(0,0); glVertex3f(w, floor_y, -d)
    glTexCoord2f(4,0); glVertex3f(w, floor_y,  d)
    glTexCoord2f(4,4); glVertex3f(w, h,        d)
    glTexCoord2f(0,4); glVertex3f(w, h,       -d)
    glEnd()

    glDisable(GL_TEXTURE_2D)



def draw_grid_cells():
    glColor3f(0.7,0.7,0.7)
    glBegin(GL_LINES)
    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            x,y,z = grid_to_world(c,r)
            s = CELL_SIZE * 0.35
            glVertex3f(x - s, y - 0.05, z - s)
            glVertex3f(x + s, y - 0.05, z - s)
            glVertex3f(x + s, y - 0.05, z - s)
            glVertex3f(x + s, y - 0.05, z + s)
            glVertex3f(x + s, y - 0.05, z + s)
            glVertex3f(x - s, y - 0.05, z + s)
            glVertex3f(x - s, y - 0.05, z + s)
            glVertex3f(x - s, y - 0.05, z - s)
    glEnd()

def draw_items_and_collector():
    for it in items:
        x,y,z = grid_to_world(it['col'], it['row'])
        glPushMatrix()
        glTranslatef(x, y, z)
        glMaterialfv(GL_FRONT, GL_AMBIENT_AND_DIFFUSE, (1.0,1.0,1.0,1))
        draw_cube_textured(tex_ids[it['type']], size=0.12)
        glPopMatrix()
    cx, cy, cz = grid_to_world(collector_col, GRID_ROWS - 1)
    glPushMatrix()
    glTranslatef(cx, cy - 0.05, cz)
    glScalef(0.6, 0.2, 0.6)
    glMaterialfv(GL_FRONT, GL_AMBIENT_AND_DIFFUSE, (0.8,0.6,1.0,1))
    draw_cube_textured(tex_ids['collector'], size=0.25)
    glPopMatrix()

# ---------- GL setup ----------
def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    light_pos = [2.0, 4.0, 2.0, 1.0]
    glLightfv(GL_LIGHT0, GL_POSITION, light_pos)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (1.0,1.0,1.0,1.0))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (1.0,1.0,1.0,1.0))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.2,0.2,0.2,1.0))
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT, GL_AMBIENT_AND_DIFFUSE)

def init_gl():
    glEnable(GL_DEPTH_TEST)
    glShadeModel(GL_SMOOTH)
    glClearColor(0.05, 0.05, 0.12, 1.0)
    make_textures()
    setup_lighting()

# ---------- Camera ----------
def set_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45.0, float(WINDOW_W)/float(WINDOW_H), 0.1, 50.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glTranslatef(0.0, -0.8, -cam_dist)
    glRotatef(cam_elev, 1, 0, 0)
    glRotatef(cam_angle, 0, 1, 0)

# ---------- Display ----------
def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    set_camera()
    draw_room()
    draw_grid_cells()
    draw_items_and_collector()
    glDisable(GL_LIGHTING)
    draw_text_2d(10, WINDOW_H - 30, f"Score: {score}")
    if target_mode == 'count':
        draw_text_2d(10, WINDOW_H - 55, f"Objetivo: coletar {target_value} itens")
    elif target_mode == 'specific':
        draw_text_2d(10, WINDOW_H - 55, f"Objetivo: coletar {target_value} x {target_item_type}")
    draw_text_2d(WINDOW_W - 320, WINDOW_H - 30, "Câmera: Q/E girar  Z/X zoom  W/S elev  P pausa  R reinicia  Esc menu")
    glEnable(GL_LIGHTING)
    glutSwapBuffers()

# ---------- Input handling ----------
def move_collector_left():
    global collector_col
    collector_col = max(0, collector_col - 1)

def move_collector_right():
    global collector_col
    collector_col = min(GRID_COLS - 1, collector_col + 1)

# unified move
def move_collector(dir):
    global collector_col
    if dir < 0:
        collector_col = max(0, collector_col - 1)
    else:
        collector_col = min(GRID_COLS - 1, collector_col + 1)

def keyboard(key, x, y):
    global menu_state, menu_choice, menu_type_choice, menu_amount_choice
    global game_running, paused, target_mode, target_value, target_item_type
    global cam_angle, cam_dist, cam_elev, score, collected_specific
    # ensure key is str
    if isinstance(key, bytes):
        k = key.decode('utf-8')
    else:
        k = key

    # ESC: if in game, return to menu; if in menu, exit
    if k == '\x1b':
        if game_running:
            # return to menu
            print("Voltando ao menu...")
            game_running = False
            menu_state = 'main'
            return
        else:
            # not running -> quit
            sys.exit(0)

    # Menu handling when not running
    if not game_running and menu_state in ('main', 'specific_type', 'specific_amount'):
        # reuse existing menu logic
        if menu_state == 'main':
            if k == '\r' or k == '\n':
                if menu_choice == 0:
                    target_mode = 'count'
                    target_value = amount_options[menu_amount_choice]
                    target_item_type = None
                    menu_state = 'start'
                    start_game()
                else:
                    menu_state = 'specific_type'
                    menu_type_choice = 0
            elif k in ('w','W'):
                menu_choice = max(0, menu_choice - 1)
            elif k in ('s','S'):
                menu_choice = min(len(menu_choices) - 1, menu_choice + 1)
            elif k in ('a','A'):
                menu_amount_choice = max(0, menu_amount_choice - 1)
            elif k in ('d','D'):
                menu_amount_choice = min(len(amount_options)-1, menu_amount_choice + 1)
        elif menu_state == 'specific_type':
            if k == '\r' or k == '\n':
                target_item_type = ITEM_TYPES[menu_type_choice]
                menu_state = 'specific_amount'
                menu_amount_choice = 2
            elif k in ('w','W'):
                menu_type_choice = max(0, menu_type_choice - 1)
            elif k in ('s','S'):
                menu_type_choice = min(len(ITEM_TYPES)-1, menu_type_choice + 1)
            elif k == '\x1b':
                menu_state = 'main'
        elif menu_state == 'specific_amount':
            if k == '\r' or k == '\n':
                target_value = amount_options[menu_amount_choice]
                target_mode = 'specific'
                menu_state = 'start'
                start_game()
            elif k in ('w','W'):
                menu_amount_choice = max(0, menu_amount_choice - 1)
            elif k in ('s','S'):
                menu_amount_choice = min(len(amount_options)-1, menu_amount_choice + 1)
            elif k == '\x1b':
                menu_state = 'specific_type'
        return

    # In-game controls
    if k in ('p','P'):
        paused = not paused
    if not paused and game_running:
        if k in ('a','A'):
            move_collector(-1)
        elif k in ('d','D'):
            move_collector(1)
    # camera controls
    if k in ('q','Q'):
        cam_angle -= 6
    elif k in ('e','E'):
        cam_angle += 6
    elif k in ('z','Z'):
        cam_dist = max(1.5, cam_dist - 0.3)
    elif k in ('x','X'):
        cam_dist = min(10.0, cam_dist + 0.3)
    elif k in ('w','W'):
        cam_elev = min(60, cam_elev + 4)
    elif k in ('s','S'):
        cam_elev = max(-10, cam_elev - 4)
    elif k in ('r','R'):
        reset_game_state()

def special_keyboard(key, x, y):
    global menu_state, menu_choice, menu_type_choice, menu_amount_choice
    # Arrow keys navigation
    if not game_running and menu_state == 'main':
        if key == GLUT_KEY_UP:
            menu_choice = max(0, menu_choice - 1)
        elif key == GLUT_KEY_DOWN:
            menu_choice = min(len(menu_choices)-1, menu_choice + 1)
        elif key == GLUT_KEY_LEFT:
            menu_amount_choice = max(0, menu_amount_choice - 1)
        elif key == GLUT_KEY_RIGHT:
            menu_amount_choice = min(len(amount_options)-1, menu_amount_choice + 1)
    elif not game_running and menu_state == 'specific_type':
        if key == GLUT_KEY_UP:
            menu_type_choice = max(0, menu_type_choice - 1)
        elif key == GLUT_KEY_DOWN:
            menu_type_choice = min(len(ITEM_TYPES)-1, menu_type_choice + 1)
    elif not game_running and menu_state == 'specific_amount':
        if key == GLUT_KEY_UP:
            menu_amount_choice = max(0, menu_amount_choice - 1)
        elif key == GLUT_KEY_DOWN:
            menu_amount_choice = min(len(amount_options)-1, menu_amount_choice + 1)
    else:
        # in-game arrow keys move collector
        if key == GLUT_KEY_LEFT:
            move_collector(-1)
        elif key == GLUT_KEY_RIGHT:
            move_collector(1)

# ---------- Timer / Loop ----------
def timer_func(value):
    global last_spawn_time, game_running, paused, menu_state
    now = millis()
    if menu_state == 'start':
        menu_state = 'running'
    if menu_state == 'running' and game_running and not paused:
        if now - last_spawn_time >= SPAWN_INTERVAL_MS:
            spawn_item()
            last_spawn_time = now
        update_items()
    glutPostRedisplay()
    glutTimerFunc(50, timer_func, 0)

# ---------- Menu draw ----------
def draw_menu():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glDisable(GL_LIGHTING)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, WINDOW_W, 0, WINDOW_H, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    title = "Catch & Drop - Menu"
    draw_text_2d(WINDOW_W//2 - 120, WINDOW_H - 80, title, color=(1,1,0))
    if menu_state == 'main':
        for i, choice in enumerate(menu_choices):
            prefix = "-> " if i == menu_choice else "   "
            draw_text_2d(WINDOW_W//2 - 200, WINDOW_H - 140 - i*30, f"{prefix}{choice}")
        draw_text_2d(WINDOW_W//2 - 200, WINDOW_H - 220, f"Quantidade (A/D ou ←/→): {amount_options[menu_amount_choice]}")
        draw_text_2d(WINDOW_W//2 - 200, 40, "Use W/S ou setas para navegar. Enter para escolher. Esc para sair.")
    elif menu_state == 'specific_type':
        draw_text_2d(WINDOW_W//2 - 200, WINDOW_H - 140, "Escolha o tipo de item:")
        for i, t in enumerate(ITEM_TYPES):
            prefix = "-> " if i == menu_type_choice else "   "
            draw_text_2d(WINDOW_W//2 - 200, WINDOW_H - 180 - i*30, f"{prefix}{t}")
        draw_text_2d(WINDOW_W//2 - 200, 40, "Use W/S ou setas para escolher tipo. Enter para confirmar. Esc para voltar.")
    elif menu_state == 'specific_amount':
        draw_text_2d(WINDOW_W//2 - 200, WINDOW_H - 140, f"Quantidade para {ITEM_TYPES[menu_type_choice]}:")
        for i, a in enumerate(amount_options):
            prefix = "-> " if i == menu_amount_choice else "   "
            draw_text_2d(WINDOW_W//2 - 200, WINDOW_H - 180 - i*30, f"{prefix}{a}")
        draw_text_2d(WINDOW_W//2 - 200, 40, "Use W/S ou setas para escolher quantidade. Enter para iniciar. Esc para voltar.")
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_LIGHTING)
    glutSwapBuffers()

# ---------- Reset / init game state ----------
def reset_game_state():
    global items, score, collected_specific, last_spawn_time, game_running, paused, collector_col
    items = []
    score = 0
    collected_specific = 0
    last_spawn_time = millis()
    paused = False
    collector_col = GRID_COLS // 2

def reset_spawn_timing():
    global last_spawn_time
    last_spawn_time = millis() - 300

def start_game():
    global game_running, menu_state, last_spawn_time
    reset_game_state()
    game_running = True
    last_spawn_time = millis()
    menu_state = 'running'
    print("Jogo iniciado! Objetivo:", ("Coletar " + str(target_value) if target_mode == 'count' else f"Coletar {target_value} x {target_item_type}"))

# ---------- Main ----------
def reshape(w, h):
    global WINDOW_W, WINDOW_H
    WINDOW_W, WINDOW_H = w, h
    glViewport(0,0,w,h)

def main():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_W, WINDOW_H)
    glutCreateWindow(b"Catch & Drop 3D - PyOpenGL")
    init_gl()
    # initial display function shows menu until game starts
    def display_router():
        if menu_state in ('main', 'specific_type', 'specific_amount'):
            draw_menu()
        else:
            display()
    glutDisplayFunc(display_router)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_keyboard)
    glutTimerFunc(50, timer_func, 0)
    glutMainLoop()

if __name__ == "__main__":
    print("Iniciando Catch & Drop 3D (menu sem bloqueio).")
    print("Use W/S ou setas para navegar no menu, Enter para confirmar.")
    main()

import pygame
import os
from Environment import Environment
from Level import Level
from copy import deepcopy
import argparse
import os

class LevelInstance:
    """
    Wrapper qui conserve une copie interne modifiable du niveau original.
    Garde aussi l'ensemble des targets pour restaurer '.' quand le joueur quitte une cible.
    """
    def __init__(self, level_obj):
        self.orig = level_obj
        orig_matrix = _call_method(level_obj, "get_matrix", "getMatrix")
        # matrice modifiable interne
        self.matrix = deepcopy(orig_matrix)
        # calculer l'ensemble des targets à partir de la matrice d'origine
        self.targets = set()
        for y, row in enumerate(orig_matrix):
            for x, c in enumerate(row):
                if c in ('.', '*', '+'):   # '.' target, '*' box on target, '+' player on target
                    self.targets.add((x, y))
        self.history = []
        self._update_meta()

    def _update_meta(self):
        self.player = None
        self.boxes = []
        for y, row in enumerate(self.matrix):
            for x, c in enumerate(row):
                if c == "@":
                    self.player = (x, y)
                if c in ("$", "*"):
                    self.boxes.append((x, y))

    def get_matrix(self):
        return self.matrix

    def get_player_position(self):
        return self.player

    def get_boxes(self):
        return self.boxes

    def add_to_history(self, data=None):
        self.history.append(deepcopy(self.matrix))

    def set_matrix(self, new_matrix):
        self.matrix = deepcopy(new_matrix)
        self._update_meta()

    def is_completed(self):
        """
        Retourne True quand il n'y a plus de '$' (boîtes non sur cibles).
        C'est le critère standard : toutes les boîtes doivent être sur des cibles (char '*').
        """
        for row in self.matrix:
            if "$" in row:
                return False
        return True

    def commit_back(self):
        # optionnel : pousser état vers l'objet Level d'origine si besoin
        try:
            if hasattr(self.orig, "set_matrix"):
                self.orig.set_matrix(deepcopy(self.matrix))
                return
            if hasattr(self.orig, "setMatrix"):
                self.orig.setMatrix(deepcopy(self.matrix))
                return
            for attr in ("matrix", "_matrix", "map", "_map"):
                if hasattr(self.orig, attr):
                    setattr(self.orig, attr, deepcopy(self.matrix))
                    return
        except Exception:
            pass

def _call_method(obj, *names, **kwargs):
    "Appelle la première méthode existante parmi names sur obj avec kwargs/args."
    args = kwargs.pop("_args", ())
    for n in names:
        if hasattr(obj, n):
            return getattr(obj, n)(*args, **kwargs)
    raise AttributeError(f"No method among {names} on {obj!r}")

# cache global pour les textures
IMAGES = {}
TILE_SIZE = 32  # taille par défaut (peut être recalculée selon la fenêtre)
AVAILABLE_TITLES = ['wall','box','box_on_target','space','target','player']
IMAGE_FILENAMES = {
    'wall': 'wall.png',
    'box': 'box.png',
    'box_on_target': 'box_on_target.png',
    'space': 'space.png',
    'target': 'target.png',
    'player': 'player.png',
}

def make_fallback_surface(size, color):
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    s.fill(color)
    return s

def load_textures(theme_name, tile_size=TILE_SIZE):
    """
    Charge les images depuis themes/<theme_name>/images et stocke dans IMAGES.
    Si une image manque, crée une surface de fallback colorée.
    """
    global IMAGES, TILE_SIZE
    TILE_SIZE = tile_size
    IMAGES = {}
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'themes', theme_name, 'images')
    # couleurs fallback simples (modifiable)
    fallback_colors = {
        'wall': (120,120,120,255),
        'box': (160,82,45,255),
        'box_on_target': (200,150,100,255),
        'space': (0,0,0,255),
        'target': (0,200,0,255),
        'player': (0,0,200,255),
    }
    for key in AVAILABLE_TITLES:
        fname = IMAGE_FILENAMES.get(key, key + '.png')
        path = os.path.join(base, fname)
        if os.path.isfile(path):
            try:
                img = pygame.image.load(path).convert_alpha()
                if img.get_width() != tile_size:
                    img = pygame.transform.smoothscale(img, (tile_size, tile_size))
                IMAGES[key] = img
            except Exception as e:
                IMAGES[key] = make_fallback_surface(tile_size, fallback_colors.get(key, (255,0,255,255)))
        else:
            IMAGES[key] = make_fallback_surface(tile_size, fallback_colors.get(key, (255,0,255,255)))
    return IMAGES

def drawLevel(matrix_to_draw):
    # si cache vide, charger le theme courant
    if not IMAGES:
        try:
            size = _call_method(gameLevel if 'gameLevel' in globals() else myLevel, "get_size", "getSize")
            tile_w = max(8, myEnvironment.size[0] // (size[0] or 1))
            tile_h = max(8, myEnvironment.size[1] // (size[1] or 1))
            tile = min(tile_w, tile_h)
        except Exception:
            tile = TILE_SIZE
        load_textures(theme, tile)

    box_size = IMAGES['wall'].get_width()

    rows = len(matrix_to_draw)
    cols = max(len(r) for r in matrix_to_draw) if rows else 0
    level_w = cols * box_size
    level_h = rows * box_size

    # center the level on the screen (or align top-left if smaller)
    screen_w, screen_h = myEnvironment.size
    offset_x = (screen_w - level_w) // 2 if screen_w > level_w else 0
    offset_y = (screen_h - level_h) // 2 if screen_h > level_h else 0

    # Clear full screen (background) to avoid artifacts
    myEnvironment.screen.fill((100, 100, 100))  # global background (grey)
    # Clear level area explicitly (background of the map)
    level_bg = pygame.Rect(offset_x, offset_y, level_w, level_h)
    myEnvironment.screen.fill((0, 0, 0), level_bg)

    # Draw all tiles (full redraw every frame)
    for i in range(rows):
        row = matrix_to_draw[i]
        for c in range(len(row)):
            tile_char = row[c]
            key = {
                '#': 'wall',
                ' ': 'space',
                '$': 'box',
                '.': 'target',
                '@': 'player',
                '*': 'box_on_target'
            }.get(tile_char, 'space')
            img = IMAGES.get(key)
            if img:
                myEnvironment.screen.blit(img, (offset_x + c * box_size, offset_y + i * box_size))

    # Optional: draw a border around level
    pygame.draw.rect(myEnvironment.screen, (80, 80, 80), level_bg, 4)

    # après le redraw complet, afficher le metadata en overlay si présent
    if CURRENT_METADATA:
        try:
            font = pygame.font.Font(None, 20)
            lines = []
            if CURRENT_METADATA.get("title"):
                lines.append(CURRENT_METADATA["title"])
            for c in CURRENT_METADATA.get("comments", [])[:5]:
                # n'affiche que les 1ères lignes pour éviter overflow
                lines.append(c)
            x_text = 8
            y_text = 8
            for idx, ln in enumerate(lines):
                surf = font.render(ln, True, (255, 255, 255))
                # draw a semi-transparent background for readability
                bg = pygame.Surface((surf.get_width() + 6, surf.get_height() + 4), pygame.SRCALPHA)
                bg.fill((0, 0, 0, 160))
                myEnvironment.screen.blit(bg, (x_text - 3, y_text - 2 + idx * (surf.get_height() + 2)))
                myEnvironment.screen.blit(surf, (x_text, y_text + idx * (surf.get_height() + 2)))
        except Exception:
            # si fonts non initialisés, ignore silently
            pass

    pygame.display.flip()

def movePlayer(direction, level_instance):
    """
    level_instance doit être une LevelInstance (wrapper).
    gère : déplacement, poussage de boîte, restauration correcte des cases (targets),
    mise à jour interne et redessin via drawLevel.
    """
    matrix = level_instance.get_matrix()
    pos = level_instance.get_player_position()
    if pos is None:
        return
    x, y = pos
    moved = False

    # utilitaire pour restaurer case laissée
    def restore_cell(mx, px, py):
        mx[py][px] = "." if (px, py) in level_instance.targets else " "

    if direction == "L":
        nx, ny = x - 1, y
        if nx >= 0:
            cell = matrix[ny][nx]
            # marche
            if cell == " " or cell == ".":
                restore_cell(matrix, x, y)
                matrix[ny][nx] = "@"
                moved = True
            # pousse
            elif cell == "$" or cell == "*":
                bx, by = nx - 1, ny
                if bx >= 0 and matrix[by][bx] in (" ", "."):
                    # déplacer la boite
                    matrix[by][bx] = "$" if matrix[by][bx] == " " else "*"
                    # mettre le joueur
                    restore_cell(matrix, x, y)
                    matrix[ny][nx] = "@"
                    # la case où était la boite devient '@' so handled
                    moved = True

    elif direction == "R":
        nx, ny = x + 1, y
        if nx < len(matrix[y]):
            cell = matrix[ny][nx]
            if cell == " " or cell == ".":
                restore_cell(matrix, x, y)
                matrix[ny][nx] = "@"
                moved = True
            elif cell == "$" or cell == "*":
                bx, by = nx + 1, ny
                if bx < len(matrix[ny]) and matrix[by][bx] in (" ", "."):
                    matrix[by][bx] = "$" if matrix[by][bx] == " " else "*"
                    restore_cell(matrix, x, y)
                    matrix[ny][nx] = "@"
                    moved = True

    elif direction == "U":
        nx, ny = x, y - 1
        if ny >= 0:
            cell = matrix[ny][nx]
            if cell == " " or cell == ".":
                restore_cell(matrix, x, y)
                matrix[ny][nx] = "@"
                moved = True
            elif cell == "$" or cell == "*":
                bx, by = nx, ny - 1
                if by >= 0 and matrix[by][bx] in (" ", "."):
                    matrix[by][bx] = "$" if matrix[by][bx] == " " else "*"
                    restore_cell(matrix, x, y)
                    matrix[ny][nx] = "@"
                    moved = True

    elif direction == "D":
        nx, ny = x, y + 1
        if ny < len(matrix):
            cell = matrix[ny][nx]
            if cell == " " or cell == ".":
                restore_cell(matrix, x, y)
                matrix[ny][nx] = "@"
                moved = True
            elif cell == "$" or cell == "*":
                bx, by = nx, ny + 1
                if by < len(matrix) and matrix[by][bx] in (" ", "."):
                    matrix[by][bx] = "$" if matrix[by][bx] == " " else "*"
                    restore_cell(matrix, x, y)
                    matrix[ny][nx] = "@"
                    moved = True

    if moved:
        # sauvegarde interne et met à jour meta
        level_instance.set_matrix(matrix)
        # redessine la vue à partir de l'instance
        drawLevel(level_instance.get_matrix())

        # Vérification d'achèvement correcte : plus aucune boite '$' restante
        if level_instance.is_completed():
            print("Level Completed — advancing to next level")
            # petite pause visuelle
            pygame.time.delay(250)
            global current_level
            current_level += 1
            initLevel(level_set, current_level)
    
# Ajout d'une variable globale pour metadata courant
CURRENT_METADATA = None

def initLevel(level_set, level):
    global myLevel, gameLevel, CURRENT_METADATA
    myLevel = Level(level_set, level)           # objet Level d'origine
    gameLevel = LevelInstance(myLevel)          # instance interne modifiable

    # récupère le metadata depuis l'objet Level (si disponible)
    try:
        meta = myLevel.get_metadata()
    except Exception:
        try:
            meta = myLevel.getMetadata()
        except Exception:
            meta = {}
    CURRENT_METADATA = meta or {}

    # imprime en console l'intitulé + commentaires
    if CURRENT_METADATA.get("title"):
        print("===", CURRENT_METADATA["title"], "===")
    for line in CURRENT_METADATA.get("comments", []):
        print(line)
    # précharge textures et dessine le niveau
    try:
        size = gameLevel.get_matrix()
        rows = len(size)
        cols = max(len(r) for r in size) if rows else 0
        tile_w = max(8, myEnvironment.size[0] // (cols or 1))
        tile_h = max(8, myEnvironment.size[1] // (rows or 1))
        tile = min(tile_w, tile_h)
    except Exception:
        tile = TILE_SIZE
    load_textures(theme, tile)
    drawLevel(gameLevel.get_matrix())
    global target_found
    target_found = False

# Create the environment
myEnvironment = Environment()

# ensure pygame display is initialized and myEnvironment.screen exists
import pygame
pygame.init()
if not hasattr(myEnvironment, "size") or not myEnvironment.size:
    myEnvironment.size = (640, 480)
if not getattr(myEnvironment, "screen", None):
    myEnvironment.screen = pygame.display.set_mode(myEnvironment.size)
pygame.display.set_caption("pySokoban")

# Choose a theme
theme = "default"

# Choose a level set
level_set = "original"

# Set the start Level
current_level = 1

# Initialize Level (use gameLevel after init)
initLevel(level_set, current_level)

target_found = False

# loop helper
clock = pygame.time.Clock()
FPS = 30

# Ajout simple pour changer de thème en jeu (appuyer sur 't' pour basculer)
THEME_LIST = [d for d in os.listdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'themes')) if os.path.isdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'themes', d))]
theme_index = THEME_LIST.index(theme) if theme in THEME_LIST else 0

# parse CLI args to choose texture pack
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("-t", "--texture", dest="texture", default=None,
                    help="theme de textures à charger (ex: soft, ksokoban, default)")
args, _unknown = parser.parse_known_args()

# détecte dossiers valides dans ./themes
_THEMES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "themes")
THEME_LIST = []
if os.path.isdir(_THEMES_DIR):
    THEME_LIST = [d for d in os.listdir(_THEMES_DIR) if os.path.isdir(os.path.join(_THEMES_DIR, d))]
# choisit le thème demandé ou fallback
if args.texture and args.texture in THEME_LIST:
    theme = args.texture
elif args.texture and args.texture not in THEME_LIST:
    print(f"Theme '{args.texture}' not found in themes/, using default.")
    theme = "default"
else:
    theme = "default"
# index courant pour cycle de thèmes
theme_index = THEME_LIST.index(theme) if theme in THEME_LIST else 0

# cache images (sera rempli par load_textures)
IMAGES = {}
load_textures(theme)

# dans la boucle principale : utiliser gameLevel au lieu de myLevel
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                movePlayer("L", gameLevel)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                movePlayer("R", gameLevel)
            elif event.key in (pygame.K_UP, pygame.K_w):
                movePlayer("U", gameLevel)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                movePlayer("D", gameLevel)
            elif event.key == pygame.K_t:
                theme_index = (theme_index + 1) % max(1, len(THEME_LIST))
                theme = THEME_LIST[theme_index]
                IMAGES.clear()
                load_textures(theme)
                drawLevel(gameLevel.get_matrix())
            elif event.key == pygame.K_r:
                initLevel(level_set, current_level)
            elif event.key == pygame.K_n:
                current_level += 1
                initLevel(level_set, current_level)

    pygame.display.flip()
    clock.tick(FPS)
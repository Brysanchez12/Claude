import pygame

# Grid
CELL_SIZE = 20
COLS = 28
ROWS = 31

# Screen
SCREEN_WIDTH  = COLS * CELL_SIZE          # 560
HUD_HEIGHT    = 80
SCREEN_HEIGHT = ROWS * CELL_SIZE + HUD_HEIGHT  # 700
FPS = 60
TITLE = "PAC-MAN 2 Jugadores"

# Colors
BLACK      = (0,   0,   0  )
DARK_BLUE  = (0,   0,   40 )
WALL_COLOR = (33,  33,  255)
WALL_INNER = (0,   0,   100)
DOT_COLOR  = (255, 184, 151)
WHITE      = (255, 255, 255)
YELLOW     = (255, 255, 0  )
LIME       = (0,   220, 0  )
RED        = (220, 0,   0  )
PINK       = (255, 184, 255)
CYAN       = (0,   255, 255)
ORANGE     = (255, 184, 82 )
BLUE_GHOST = (32,  32,  200)
GRAY       = (160, 160, 160)
DARK_GRAY  = (60,  60,  60 )
P1_COLOR   = YELLOW
P2_COLOR   = LIME

# Cell types
WALL         = 1
DOT          = 0
EMPTY        = 2
POWER_PELLET = 3
GHOST_DOOR   = 5

# Directions (dx, dy)
UP    = ( 0, -1)
DOWN  = ( 0,  1)
LEFT  = (-1,  0)
RIGHT = ( 1,  0)
STOP  = ( 0,  0)
ALL_DIRS = [UP, DOWN, LEFT, RIGHT]

# Speed in cells/second
PLAYER_SPEED           = 7.5
GHOST_SPEED_NORMAL     = 6.0
GHOST_SPEED_FRIGHTENED = 3.0
GHOST_SPEED_EATEN      = 14.0

# Ghost modes
G_HOUSE      = "house"
G_LEAVING    = "leaving"
G_SCATTER    = "scatter"
G_CHASE      = "chase"
G_FRIGHTENED = "frightened"
G_EATEN      = "eaten"

# Ghost scatter/chase timing cycle (seconds each phase)
GHOST_TIMING = [7, 20, 7, 20, 5, 20, 5, 9999]

# Frightened
FRIGHTENED_DURATION = 8.0
FLASH_START         = 2.0   # start flashing N sec before end

# Scoring
SCORE_DOT    = 10
SCORE_PELLET = 50
GHOST_SCORES = [200, 400, 800, 1600]

# Lives
START_LIVES = 3

# Timings
DEATH_DURATION = 2.0   # death animation duration
READY_DURATION = 2.5   # "READY!" pause duration

# Ghost leave delays (seconds after game start)
GHOST_LEAVE_DELAYS = [0.0, 5.0, 10.0, 20.0]

# Ghost house
GHOST_HOUSE_ROW_TOP    = 12
GHOST_HOUSE_ROW_BOTTOM = 16
GHOST_HOUSE_COL_LEFT   = 10
GHOST_HOUSE_COL_RIGHT  = 17
GHOST_DOOR_ROW         = 12
GHOST_DOOR_COLS        = (13, 14)
GHOST_EXIT_ROW         = 11
GHOST_EXIT_COL         = 13

# Ghost scatter targets (row, col)
SCATTER_TARGETS = [
    (0, COLS - 1),
    (0, 0),
    (ROWS - 1, COLS - 1),
    (ROWS - 1, 0),
]

# Ghost colors & names
GHOST_COLORS = [RED, PINK, CYAN, ORANGE]
GHOST_NAMES  = ["Blinky", "Pinky", "Inky", "Clyde"]

# Spawn positions
P1_SPAWN   = (23, 13)
P2_SPAWN   = (23, 14)
GHOST_SPAWN = [
    (13, 13),
    (14, 13),
    (14, 11),
    (14, 15),
]

# Controls
P1_CONTROLS = {
    UP:    pygame.K_w,
    DOWN:  pygame.K_s,
    LEFT:  pygame.K_a,
    RIGHT: pygame.K_d,
}
P2_CONTROLS = {
    UP:    pygame.K_UP,
    DOWN:  pygame.K_DOWN,
    LEFT:  pygame.K_LEFT,
    RIGHT: pygame.K_RIGHT,
}

# Tunnel
TUNNEL_ROW = 14

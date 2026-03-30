import pygame
from .constants import *

# Classic Pac-Man maze (28 cols x 31 rows)
# # = wall  . = dot  * = power pellet  ' ' = empty  - = ghost door
MAZE_TEMPLATE = [
    "############################",   # 0
    "#............##............#",   # 1
    "#.####.#####.##.#####.####.#",   # 2
    "#*####.#####.##.#####.####*#",   # 3
    "#.####.#####.##.#####.####.#",   # 4
    "#..........................#",   # 5
    "#.####.##.########.##.####.#",   # 6
    "#.####.##.########.##.####.#",   # 7
    "#......##....##....##......#",   # 8
    "######.#####.##.#####.######",   # 9
    "######.#####.##.#####.######",   # 10
    "######.##          ##.######",   # 11
    "######.## ###--### ##.######",   # 12  (ghost house top + door)
    "######.## #      # ##.######",   # 13  (ghost house interior)
    "      .   #      #   .      ",   # 14  (tunnel row + ghost house walls)
    "######.## #      # ##.######",   # 15  (ghost house interior)
    "######.## ######## ##.######",   # 16  (ghost house bottom)
    "######.##          ##.######",   # 17
    "######.## ######## ##.######",   # 18
    "######.## ######## ##.######",   # 19
    "#............##............#",   # 20
    "#.####.#####.##.#####.####.#",   # 21
    "#.####.#####.##.#####.####.#",   # 22
    "#*..##................##..*#",   # 23
    "###.##.##.########.##.##.###",   # 24
    "###.##.##.########.##.##.###",   # 25
    "#......##....##....##......#",   # 26
    "#.##########.##.##########.#",   # 27
    "#.##########.##.##########.#",   # 28
    "#..........................#",   # 29
    "############################",   # 30
]

_CHAR_MAP = {
    '#': WALL,
    '.': DOT,
    '*': POWER_PELLET,
    ' ': EMPTY,
    '-': GHOST_DOOR,
}


def build_grid():
    grid = []
    for row_str in MAZE_TEMPLATE:
        row = [_CHAR_MAP.get(ch, EMPTY) for ch in row_str]
        grid.append(row)
    return grid


def get_cell(grid, row, col):
    if row == TUNNEL_ROW:
        col = col % COLS
    if 0 <= row < ROWS and 0 <= col < COLS:
        return grid[row][col]
    return WALL


def passable_player(grid, row, col):
    """Return True if a player can enter (row, col)."""
    if row == TUNNEL_ROW:
        col = col % COLS
    if col < 0 or col >= COLS or row < 0 or row >= ROWS:
        return False
    cell = grid[row][col]
    return cell != WALL and cell != GHOST_DOOR


def passable_ghost(grid, row, col, mode):
    """Return True if a ghost with the given mode can enter (row, col)."""
    if row == TUNNEL_ROW:
        col = col % COLS
    if col < 0 or col >= COLS or row < 0 or row >= ROWS:
        return False
    cell = grid[row][col]
    if cell == WALL:
        return False
    if cell == GHOST_DOOR:
        return mode in (G_LEAVING, G_EATEN)
    return True


class Maze:
    def __init__(self):
        self.reset()

    def reset(self):
        self.grid = build_grid()
        self.total_dots = sum(
            1 for row in self.grid for cell in row
            if cell in (DOT, POWER_PELLET)
        )
        self.dots_eaten = 0
        self._wall_surf = None
        self._build_walls()

    def _build_walls(self):
        surf = pygame.Surface((SCREEN_WIDTH, ROWS * CELL_SIZE))
        surf.fill(DARK_BLUE)
        for r in range(ROWS):
            for c in range(COLS):
                cell = self.grid[r][c]
                x, y = c * CELL_SIZE, r * CELL_SIZE
                if cell == WALL:
                    pygame.draw.rect(surf, WALL_COLOR, (x, y, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(surf, WALL_INNER,
                                     (x + 3, y + 3, CELL_SIZE - 6, CELL_SIZE - 6))
                elif cell == GHOST_DOOR:
                    pygame.draw.rect(surf, DARK_BLUE, (x, y, CELL_SIZE, CELL_SIZE))
                    mid = y + CELL_SIZE // 2
                    pygame.draw.line(surf, PINK, (x, mid), (x + CELL_SIZE, mid), 3)
        self._wall_surf = surf

    def draw(self, screen, oy=0):
        if self._wall_surf:
            screen.blit(self._wall_surf, (0, oy))
        t = pygame.time.get_ticks() / 1000
        pellet_r = 5 + int(1.5 * abs(__import__('math').sin(t * 3)))
        for r in range(ROWS):
            for c in range(COLS):
                cell = self.grid[r][c]
                if cell not in (DOT, POWER_PELLET):
                    continue
                cx = c * CELL_SIZE + CELL_SIZE // 2
                cy = r * CELL_SIZE + CELL_SIZE // 2 + oy
                if cell == DOT:
                    pygame.draw.circle(screen, DOT_COLOR, (cx, cy), 2)
                else:
                    pygame.draw.circle(screen, DOT_COLOR, (cx, cy), pellet_r)

    def eat(self, row, col):
        """Eat dot/pellet at (row, col). Returns (score, is_power_pellet)."""
        cell = self.grid[row][col]
        if cell == DOT:
            self.grid[row][col] = EMPTY
            self.dots_eaten += 1
            return SCORE_DOT, False
        if cell == POWER_PELLET:
            self.grid[row][col] = EMPTY
            self.dots_eaten += 1
            return SCORE_PELLET, True
        return 0, False

    @property
    def complete(self):
        return self.dots_eaten >= self.total_dots

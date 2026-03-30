import pygame
import math
import random
from collections import deque
from .constants import *
from .maze import passable_ghost, get_cell


def _opposite(d):
    return (-d[0], -d[1])


def _bfs_next_dir(grid, start_r, start_c, target_r, target_c, mode):
    """BFS to find the first direction toward (target_r, target_c)."""
    if (start_r, start_c) == (target_r, target_c):
        return STOP

    visited = {(start_r, start_c): None}
    queue = deque([(start_r, start_c)])

    while queue:
        r, c = queue.popleft()
        for d in ALL_DIRS:
            nr = r + d[1]
            nc = (c + d[0]) % COLS if r == TUNNEL_ROW else c + d[0]
            if (nr, nc) in visited:
                continue
            if not passable_ghost(grid, nr, nc, mode):
                continue
            visited[(nr, nc)] = (r, c, d)
            if nr == target_r and nc == target_c:
                # Trace back to first step
                node = visited[(nr, nc)]
                while node:
                    pr, pc, pd = node
                    if (pr, pc) == (start_r, start_c):
                        return pd
                    node = visited.get((pr, pc))
                return d
            queue.append((nr, nc))
    return STOP


def _heuristic_dir(grid, row, col, target_r, target_c, forbidden, mode):
    """Choose direction minimising Manhattan distance; no reversal."""
    best_d  = None
    best_dist = 10**9
    for d in ALL_DIRS:
        if d == forbidden:
            continue
        nr = row + d[1]
        nc = (col + d[0]) % COLS if row == TUNNEL_ROW else col + d[0]
        if not passable_ghost(grid, nr, nc, mode):
            continue
        dist = abs(nr - target_r) + abs(nc - target_c)
        if dist < best_dist:
            best_dist = dist
            best_d = d
    return best_d or forbidden


class Ghost:
    def __init__(self, idx, spawn, color, name, leave_delay):
        self.idx         = idx
        self.spawn       = spawn
        self.color       = color
        self.name        = name
        self.leave_delay = leave_delay
        self.reset()

    # ------------------------------------------------------------------
    def reset(self):
        r, c = self.spawn
        self.row, self.col = r, c
        self.t_row, self.t_col = r, c
        self.progress   = 1.0
        self.direction  = UP
        self.mode       = G_HOUSE
        self.prev_mode  = G_SCATTER
        self.fright_t   = 0.0        # remaining frightened time
        self.eaten_score = 0
        self._bounce_dir = DOWN      # direction while in house
        self._leave_timer = self.leave_delay
        self._cycle_idx   = 0
        self._cycle_t     = 0.0

    # ------------------------------------------------------------------
    def set_frightened(self):
        if self.mode in (G_HOUSE, G_LEAVING, G_EATEN):
            return
        if self.mode != G_FRIGHTENED:
            self.prev_mode = self.mode
            # Reverse direction when entering frightened
            self.direction = _opposite(self.direction)
        self.mode    = G_FRIGHTENED
        self.fright_t = FRIGHTENED_DURATION

    def set_eaten(self, ghost_idx_score):
        self.mode       = G_EATEN
        self.eaten_score = ghost_idx_score

    # ------------------------------------------------------------------
    def _speed(self):
        if self.mode == G_EATEN:
            return GHOST_SPEED_EATEN
        if self.mode == G_FRIGHTENED:
            return GHOST_SPEED_FRIGHTENED
        return GHOST_SPEED_NORMAL

    # ------------------------------------------------------------------
    def update(self, dt, maze, players):
        grid = maze.grid

        # -- Frightened countdown
        if self.mode == G_FRIGHTENED:
            self.fright_t -= dt
            if self.fright_t <= 0:
                self.mode = self.prev_mode

        # -- Leave-house timer
        if self.mode == G_HOUSE:
            self._leave_timer -= dt
            if self._leave_timer <= 0:
                self.mode = G_LEAVING

        # -- Scatter/chase cycle
        if self.mode in (G_SCATTER, G_CHASE):
            self._cycle_t += dt
            if self._cycle_idx < len(GHOST_TIMING) - 1:
                if self._cycle_t >= GHOST_TIMING[self._cycle_idx]:
                    self._cycle_t = 0.0
                    self._cycle_idx += 1
                    new_mode = G_SCATTER if self._cycle_idx % 2 == 0 else G_CHASE
                    if new_mode != self.mode:
                        self.direction = _opposite(self.direction)
                        self.mode = new_mode

        speed = self._speed()

        if self.progress >= 1.0:
            self.row, self.col = self.t_row, self.t_col
            self.progress = 1.0
            next_r, next_c = self._choose_next(grid, players)
            if (next_r, next_c) != (self.row, self.col):
                d = (next_c - self.col, next_r - self.row)
                # Tunnel col correction
                if abs(d[0]) > 1:
                    d = (-d[0] // abs(d[0]), d[1])
                self.direction = d
                self.t_row = next_r
                self.t_col = next_c % COLS
                self.progress = 0.0
        else:
            self.progress = min(1.0, self.progress + speed * dt)

    # ------------------------------------------------------------------
    def _choose_next(self, grid, players):
        row, col = self.row, self.col
        mode = self.mode

        if mode == G_HOUSE:
            return self._bounce(grid)

        if mode == G_LEAVING:
            # Move to exit row, then enter normal mode
            target = (GHOST_EXIT_ROW, GHOST_EXIT_COL)
            if (row, col) == target:
                self.mode = G_SCATTER
                return row, col
            d = _bfs_next_dir(grid, row, col, *target, mode)
            if d and d != STOP:
                return row + d[1], (col + d[0]) % COLS
            return row, col

        if mode == G_EATEN:
            # Go back to ghost house entrance
            target_r, target_c = GHOST_DOOR_ROW, GHOST_DOOR_COLS[0]
            if row == target_r and col in GHOST_DOOR_COLS:
                # Inside or at door — go to center of house
                if row < 14:
                    return row + 1, col
                # Arrived at center, reset
                self.mode = G_SCATTER
                self._cycle_idx = 0
                self._cycle_t   = 0.0
                return row, col
            d = _bfs_next_dir(grid, row, col, target_r, target_c, mode)
            if d and d != STOP:
                return row + d[1], (col + d[0]) % COLS
            return row, col

        if mode == G_FRIGHTENED:
            # Random valid direction, no reversal
            opp = _opposite(self.direction)
            choices = []
            for d in ALL_DIRS:
                if d == opp:
                    continue
                nr = row + d[1]
                nc = (col + d[0]) % COLS if row == TUNNEL_ROW else col + d[0]
                if passable_ghost(grid, nr, nc, mode):
                    choices.append((nr, nc))
            if choices:
                return random.choice(choices)
            # Forced reversal
            d = opp
            return row + d[1], (col + d[0]) % COLS

        # SCATTER or CHASE
        target = self._target(grid, players, mode)
        opp = _opposite(self.direction)
        d = _heuristic_dir(grid, row, col, target[0], target[1], opp, mode)
        if d:
            nc = (col + d[0]) % COLS if row == TUNNEL_ROW else col + d[0]
            return row + d[1], nc
        return row, col

    def _bounce(self, grid):
        """Bounce up/down inside ghost house."""
        nr = self.row + self._bounce_dir[1]
        nc = self.col + self._bounce_dir[0]
        if not passable_ghost(grid, nr, nc, G_HOUSE):
            self._bounce_dir = _opposite(self._bounce_dir)
            nr = self.row + self._bounce_dir[1]
            nc = self.col
        return nr, nc

    def _nearest_player(self, players):
        living = [p for p in players if p.alive and not p.dying]
        if not living:
            return players[0]
        pr, pc = self.row, self.col
        return min(living, key=lambda p: abs(p.row - pr) + abs(p.col - pc))

    def _target(self, grid, players, mode):
        if mode == G_SCATTER:
            return SCATTER_TARGETS[self.idx]
        # CHASE
        p = self._nearest_player(players)
        pr, pc = p.row, p.col
        pd = p.direction
        if self.idx == 0:   # Blinky — target player directly
            return pr, pc
        if self.idx == 1:   # Pinky — 4 tiles ahead of player
            return pr + pd[1] * 4, pc + pd[0] * 4
        if self.idx == 2:   # Inky — slightly random offset
            return pr + random.choice([-2, 0, 2]), pc + random.choice([-2, 0, 2])
        # Clyde — chase if far, scatter if close
        dist = abs(self.row - pr) + abs(self.col - pc)
        if dist > 8:
            return pr, pc
        return SCATTER_TARGETS[self.idx]

    # ------------------------------------------------------------------
    @property
    def px(self):
        sx = self.col  * CELL_SIZE + CELL_SIZE // 2
        ex = self.t_col * CELL_SIZE + CELL_SIZE // 2
        diff = ex - sx
        if abs(diff) > SCREEN_WIDTH // 2:
            diff = -diff
        return sx + diff * self.progress

    @property
    def py(self):
        sy = self.row  * CELL_SIZE + CELL_SIZE // 2
        ey = self.t_row * CELL_SIZE + CELL_SIZE // 2
        return sy + (ey - sy) * self.progress

    def get_cell(self):
        if self.progress < 0.5:
            return self.row, self.col
        return self.t_row, self.t_col

    # ------------------------------------------------------------------
    def draw(self, screen, oy=0):
        x = int(self.px)
        y = int(self.py) + oy
        r = CELL_SIZE // 2 - 1

        t = pygame.time.get_ticks() / 1000

        if self.mode == G_EATEN:
            # Only eyes visible
            self._draw_eyes(screen, x, y, r)
            return

        # Body color
        if self.mode == G_FRIGHTENED:
            if self.fright_t <= FLASH_START and int(t * 4) % 2 == 0:
                color = WHITE
            else:
                color = BLUE_GHOST
        else:
            color = self.color

        # Ghost body: circle top + rectangle bottom + wavy hem
        body_rect = pygame.Rect(x - r, y - r, r * 2, r * 2)
        pygame.draw.ellipse(screen, color, body_rect)
        pygame.draw.rect(screen, color, (x - r, y, r * 2, r))

        # Wavy bottom hem
        hem_y = y + r
        wave_w = r * 2 // 3
        for i in range(3):
            cx = (x - r) + i * wave_w + wave_w // 2
            pygame.draw.circle(screen, DARK_BLUE, (cx, hem_y), wave_w // 2)

        if self.mode != G_FRIGHTENED:
            self._draw_eyes(screen, x, y, r)
        else:
            # Frightened face
            eye_y = y - r // 4
            for ex2 in (x - r // 3, x + r // 3):
                pygame.draw.circle(screen, WHITE, (ex2, eye_y), 2)
            # Jagged mouth
            my = y + r // 4
            pts = [(x - r // 2, my + 3)]
            step = r // 3
            for i in range(4):
                pts.append((x - r // 2 + i * step, my + (3 if i % 2 == 0 else -3)))
            pts.append((x + r // 2, my + 3))
            if len(pts) >= 2:
                pygame.draw.lines(screen, WHITE, False, pts, 1)

    def _draw_eyes(self, screen, x, y, r):
        for ox in (-r // 3, r // 3):
            ex = x + ox
            ey = y - r // 4
            pygame.draw.circle(screen, WHITE, (ex, ey), r // 4)
            # Pupil follows direction
            dx, dy = self.direction if self.direction != STOP else (1, 0)
            pygame.draw.circle(screen, (0, 0, 150),
                                (ex + dx * 2, ey + dy * 2), r // 7)

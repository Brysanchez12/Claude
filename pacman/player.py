import pygame
import math
from .constants import *
from .maze import passable_player


def _cell_center(row, col):
    return col * CELL_SIZE + CELL_SIZE // 2, row * CELL_SIZE + CELL_SIZE // 2


class Player:
    def __init__(self, num, spawn, color, controls, start_dir):
        self.num        = num
        self.spawn      = spawn
        self.color      = color
        self.controls   = controls   # {direction: key, ...}
        self.start_dir  = start_dir
        self.score      = 0
        self.lives      = START_LIVES
        self.reset()

    # ------------------------------------------------------------------
    def reset(self):
        r, c = self.spawn
        self.row, self.col = r, c
        self.t_row, self.t_col = r, c  # target cell
        self.progress   = 1.0          # 0..1 between current and target
        self.direction  = self.start_dir
        self.queued     = self.start_dir
        self.alive      = True
        self.dying      = False
        self.die_timer  = 0.0
        self._mouth     = 45           # degrees
        self._opening   = False
        self._anim_t    = 0.0

    def reset_position(self):
        """Respawn at starting position, keep lives/score."""
        r, c = self.spawn
        self.row, self.col = r, c
        self.t_row, self.t_col = r, c
        self.progress  = 1.0
        self.direction = self.start_dir
        self.queued    = self.start_dir
        self.dying     = False
        self.die_timer = 0.0
        self._mouth    = 45

    # ------------------------------------------------------------------
    def handle_input(self, keys):
        if self.dying or not self.alive:
            return
        for d, k in self.controls.items():
            if keys[k]:
                self.queued = d

    def update(self, dt, maze):
        if self.dying:
            self.die_timer += dt
            # Mouth opens progressively
            self._mouth = min(360, int(self.die_timer / DEATH_DURATION * 360))
            if self.die_timer >= DEATH_DURATION:
                self.lives -= 1
                if self.lives > 0:
                    self.reset_position()
                else:
                    self.alive = False
                    self.dying = False
            return

        if not self.alive:
            return

        speed = PLAYER_SPEED  # cells per second

        if self.progress >= 1.0:
            # Arrived at target cell — eat anything here
            self.row, self.col = self.t_row, self.t_col
            self.progress = 1.0

            # Try queued direction first, then current
            for d in (self.queued, self.direction):
                nr = self.row + d[1]
                nc = (self.col + d[0]) % COLS if self.row == TUNNEL_ROW else self.col + d[0]
                if passable_player(maze.grid, nr, nc):
                    self.direction = d
                    self.t_row = nr
                    self.t_col = nc % COLS
                    self.progress = 0.0
                    break
        else:
            self.progress = min(1.0, self.progress + speed * dt)

        # Mouth animation
        if self.direction != STOP:
            self._anim_t += dt
            if self._anim_t >= 0.05:
                self._anim_t = 0.0
                if self._opening:
                    self._mouth -= 5
                    if self._mouth <= 0:
                        self._opening = False
                else:
                    self._mouth += 5
                    if self._mouth >= 45:
                        self._opening = True
        else:
            self._mouth = 45

    # ------------------------------------------------------------------
    @property
    def px(self):
        sx = self.col  * CELL_SIZE + CELL_SIZE // 2
        ex = self.t_col * CELL_SIZE + CELL_SIZE // 2
        # Tunnel wrap correction
        diff = ex - sx
        if abs(diff) > SCREEN_WIDTH // 2:
            if diff > 0:
                diff -= SCREEN_WIDTH
            else:
                diff += SCREEN_WIDTH
        return sx + diff * self.progress

    @property
    def py(self):
        sy = self.row  * CELL_SIZE + CELL_SIZE // 2
        ey = self.t_row * CELL_SIZE + CELL_SIZE // 2
        return sy + (ey - sy) * self.progress

    def get_cell(self):
        """Return the cell the player is currently occupying."""
        if self.progress < 0.5:
            return self.row, self.col
        return self.t_row, self.t_col

    # ------------------------------------------------------------------
    def start_dying(self):
        if not self.dying and self.alive:
            self.dying = True
            self.die_timer = 0.0
            self.direction = STOP

    # ------------------------------------------------------------------
    _FACE_ANGLE = {RIGHT: 0, LEFT: 180, UP: 90, DOWN: 270, STOP: 0}

    def draw(self, screen, oy=0):
        if not self.alive:
            return
        x = int(self.px)
        y = int(self.py) + oy
        r = CELL_SIZE // 2 - 1

        if self.dying:
            # Dying: circle collapses from mouth side
            angle = self._mouth
            if angle >= 360:
                return
            self._draw_pie(screen, x, y, r, 0, angle)
        else:
            face = self._FACE_ANGLE.get(self.direction, 0)
            self._draw_pie(screen, x, y, r, face, self._mouth)

        # Eye
        if not self.dying:
            face = self._FACE_ANGLE.get(self.direction, 0)
            ex = x + int(r * 0.55 * math.cos(math.radians(face + 65)))
            ey = y - int(r * 0.55 * math.sin(math.radians(face + 65)))
            pygame.draw.circle(screen, BLACK, (ex, ey), max(1, r // 5))

    def _draw_pie(self, screen, x, y, r, face, mouth):
        """Draw pacman as a filled circle with a mouth wedge cut out."""
        pygame.draw.circle(screen, self.color, (x, y), r)
        if mouth <= 0:
            return
        half = mouth / 2
        # Mouth wedge points
        pts = [(x, y)]
        for a in range(int(face - half), int(face + half) + 1, 2):
            rad = math.radians(a)
            pts.append((x + int(r * math.cos(rad)), y - int(r * math.sin(rad))))
        if len(pts) >= 3:
            pygame.draw.polygon(screen, BLACK, pts)

    def draw_hud(self, screen, label, lx, ly):
        """Draw lives icons and score label for this player."""
        font_big   = pygame.font.SysFont("monospace", 18, bold=True)
        font_small = pygame.font.SysFont("monospace", 14)
        # Label + score
        txt = font_big.render(f"P{self.num}: {self.score}", True, self.color)
        screen.blit(txt, (lx, ly))
        # Lives icons
        for i in range(self.lives):
            ix = lx + i * (CELL_SIZE + 2)
            iy = ly + 22
            if self.alive:
                pygame.draw.circle(screen, self.color, (ix + CELL_SIZE // 2, iy + CELL_SIZE // 2), CELL_SIZE // 2 - 2)

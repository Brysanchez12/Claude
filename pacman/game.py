import pygame
import math
from .constants import *
from .maze import Maze
from .player import Player
from .ghost import Ghost

# States
S_MENU     = "menu"
S_READY    = "ready"
S_PLAYING  = "playing"
S_DYING    = "dying"
S_PAUSED   = "paused"
S_WIN      = "win"
S_GAMEOVER = "gameover"

OY = HUD_HEIGHT  # vertical offset for the maze (below HUD)


def _make_players():
    p1 = Player(1, P1_SPAWN, P1_COLOR, P1_CONTROLS, LEFT)
    p2 = Player(2, P2_SPAWN, P2_COLOR, P2_CONTROLS, RIGHT)
    return p1, p2


def _make_ghosts():
    ghosts = []
    for i in range(4):
        g = Ghost(i, GHOST_SPAWN[i], GHOST_COLORS[i],
                  GHOST_NAMES[i], GHOST_LEAVE_DELAYS[i])
        ghosts.append(g)
    return ghosts


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock  = pygame.time.Clock()
        self.font_big   = pygame.font.SysFont("monospace", 36, bold=True)
        self.font_med   = pygame.font.SysFont("monospace", 22, bold=True)
        self.font_small = pygame.font.SysFont("monospace", 16)
        self._new_game()

    # ------------------------------------------------------------------
    def _new_game(self):
        self.maze    = Maze()
        self.p1, self.p2 = _make_players()
        self.ghosts  = _make_ghosts()
        self.state   = S_MENU
        self._ready_t  = 0.0
        self._ghost_score_seq = 0   # how many ghosts eaten in current frightened phase
        self._flash_msgs = []       # [(text, color, x, y, timer)]
        self._level  = 1

    def _start_round(self):
        self.maze.reset()
        self.p1.reset_position()
        self.p2.reset_position()
        for g in self.ghosts:
            g.reset()
        self._ghost_score_seq = 0
        self.state  = S_READY
        self._ready_t = READY_DURATION

    # ------------------------------------------------------------------
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 0.05)  # cap delta time

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                self._handle_event(event)

            self._update(dt)
            self._draw()
            pygame.display.flip()

    # ------------------------------------------------------------------
    def _handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        k = event.key

        if self.state == S_MENU:
            if k in (pygame.K_RETURN, pygame.K_SPACE):
                self._start_round()
            if k == pygame.K_ESCAPE:
                pygame.event.post(pygame.event.Event(pygame.QUIT))

        elif self.state == S_PLAYING:
            if k == pygame.K_ESCAPE or k == pygame.K_p:
                self.state = S_PAUSED
            if k == pygame.K_F4:
                self._new_game()

        elif self.state == S_PAUSED:
            if k in (pygame.K_ESCAPE, pygame.K_p):
                self.state = S_PLAYING

        elif self.state in (S_WIN, S_GAMEOVER):
            if k in (pygame.K_RETURN, pygame.K_SPACE):
                self._new_game()

    # ------------------------------------------------------------------
    def _update(self, dt):
        if self.state == S_READY:
            self._ready_t -= dt
            if self._ready_t <= 0:
                self.state = S_PLAYING

        elif self.state == S_PLAYING:
            keys = pygame.key.get_pressed()
            self.p1.handle_input(keys)
            self.p2.handle_input(keys)
            self.p1.update(dt, self.maze)
            self.p2.update(dt, self.maze)

            # Eat dots
            for p in (self.p1, self.p2):
                if p.alive and not p.dying:
                    r, c = p.get_cell()
                    score, is_pellet = self.maze.eat(r, c)
                    if score:
                        p.score += score
                        self._flash(f"+{score}", p.color,
                                    int(p.px), int(p.py) + OY - 12)
                    if is_pellet:
                        self._ghost_score_seq = 0
                        for g in self.ghosts:
                            g.set_frightened()

            # Update ghosts
            for g in self.ghosts:
                g.update(dt, self.maze, [self.p1, self.p2])

            # Ghost collisions
            self._check_ghost_collisions()

            # Check win
            if self.maze.complete:
                self.state = S_WIN

            # Check game over
            if not self.p1.alive and not self.p2.alive:
                self.state = S_GAMEOVER

            # Check if players are still dying
            if (self.p1.dying or self.p2.dying) and self.state == S_PLAYING:
                pass  # handled inside player.update

            # Update flash messages
            self._flash_msgs = [
                (txt, col, x, y, t - dt)
                for txt, col, x, y, t in self._flash_msgs if t - dt > 0
            ]

        elif self.state == S_DYING:
            pass  # handled inside player.update

    def _check_ghost_collisions(self):
        threshold = CELL_SIZE * 0.8
        for g in self.ghosts:
            if g.mode == G_EATEN:
                continue
            gr, gc = g.get_cell()
            for p in (self.p1, self.p2):
                if not p.alive or p.dying:
                    continue
                pr, pc = p.get_cell()
                dist = math.hypot(p.px - g.px, p.py - g.py)
                if dist < threshold:
                    if g.mode == G_FRIGHTENED:
                        # Eat ghost
                        self._ghost_score_seq = min(self._ghost_score_seq, 3)
                        pts = GHOST_SCORES[self._ghost_score_seq]
                        self._ghost_score_seq += 1
                        p.score += pts
                        self._flash(str(pts), WHITE, int(g.px), int(g.py) + OY)
                        g.set_eaten(pts)
                    else:
                        # Player dies
                        p.start_dying()

    # ------------------------------------------------------------------
    def _flash(self, text, color, x, y):
        self._flash_msgs.append((text, color, x, y, 1.2))

    # ------------------------------------------------------------------
    def _draw(self):
        self.screen.fill(BLACK)

        if self.state == S_MENU:
            self._draw_menu()
            return

        # Maze + entities
        self.maze.draw(self.screen, oy=OY)
        for g in self.ghosts:
            g.draw(self.screen, oy=OY)
        self.p1.draw(self.screen, oy=OY)
        self.p2.draw(self.screen, oy=OY)

        # Flash messages
        for txt, col, x, y, _ in self._flash_msgs:
            surf = self.font_small.render(txt, True, col)
            self.screen.blit(surf, (x - surf.get_width() // 2, y))

        # HUD
        self._draw_hud()

        if self.state == S_READY:
            self._draw_centered("LISTO!", YELLOW, SCREEN_HEIGHT // 2)

        if self.state == S_PAUSED:
            self._draw_overlay()
            self._draw_centered("PAUSA", WHITE, SCREEN_HEIGHT // 2 - 20)
            self._draw_centered("P para continuar", GRAY, SCREEN_HEIGHT // 2 + 20)

        if self.state == S_WIN:
            self._draw_overlay()
            winner = self._winner_text()
            self._draw_centered("GANASTE!", YELLOW, SCREEN_HEIGHT // 2 - 40)
            self._draw_centered(winner, WHITE, SCREEN_HEIGHT // 2 + 10)
            self._draw_centered("ENTER para reiniciar", GRAY, SCREEN_HEIGHT // 2 + 50)

        if self.state == S_GAMEOVER:
            self._draw_overlay()
            winner = self._winner_text()
            self._draw_centered("GAME OVER", RED, SCREEN_HEIGHT // 2 - 40)
            self._draw_centered(winner, WHITE, SCREEN_HEIGHT // 2 + 10)
            self._draw_centered("ENTER para reiniciar", GRAY, SCREEN_HEIGHT // 2 + 50)

    def _draw_hud(self):
        # Background bar
        pygame.draw.rect(self.screen, DARK_GRAY, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
        pygame.draw.line(self.screen, WALL_COLOR, (0, HUD_HEIGHT), (SCREEN_WIDTH, HUD_HEIGHT), 2)

        self.p1.draw_hud(self.screen, "P1", 10, 8)
        self.p2.draw_hud(self.screen, "P2", SCREEN_WIDTH // 2 + 10, 8)

        # Center: dots remaining
        left = self.maze.total_dots - self.maze.dots_eaten
        info = self.font_small.render(f"Puntos: {left}", True, DOT_COLOR)
        self.screen.blit(info, (SCREEN_WIDTH // 2 - info.get_width() // 2, HUD_HEIGHT - 20))

        # Controls reminder (tiny)
        c1 = self.font_small.render("P1: WASD", True, P1_COLOR)
        c2 = self.font_small.render("P2: Flechas", True, P2_COLOR)
        self.screen.blit(c1, (10, HUD_HEIGHT - 20))
        self.screen.blit(c2, (SCREEN_WIDTH - c2.get_width() - 10, HUD_HEIGHT - 20))

    def _draw_menu(self):
        self.screen.fill(DARK_BLUE)
        self._draw_centered("PAC-MAN", YELLOW, 120, big=True)
        self._draw_centered("2 JUGADORES", WHITE, 175)
        self._draw_centered("", WHITE, 210)
        self._draw_centered("Jugador 1: WASD", P1_COLOR, 250)
        self._draw_centered("Jugador 2: Flechas", P2_COLOR, 280)
        self._draw_centered("", WHITE, 310)
        self._draw_centered("Come todos los puntos", GRAY, 340)
        self._draw_centered("Pellet de poder = fantasmas azules", GRAY, 365)
        self._draw_centered("", WHITE, 395)
        t = pygame.time.get_ticks() / 1000
        if int(t * 2) % 2 == 0:
            self._draw_centered("ENTER para empezar", WHITE, 430)

    def _draw_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

    def _draw_centered(self, text, color, y, big=False):
        font = self.font_big if big else self.font_med
        surf = font.render(text, True, color)
        self.screen.blit(surf, (SCREEN_WIDTH // 2 - surf.get_width() // 2, y))

    def _winner_text(self):
        s1, s2 = self.p1.score, self.p2.score
        if not self.p1.alive and not self.p2.alive:
            if s1 > s2:
                return f"Jugador 1 gana! {s1} vs {s2}"
            elif s2 > s1:
                return f"Jugador 2 gana! {s2} vs {s1}"
            return "Empate!"
        if self.p1.alive and not self.p2.alive:
            return f"Jugador 1 gana! {s1} pts"
        if self.p2.alive and not self.p1.alive:
            return f"Jugador 2 gana! {s2} pts"
        if s1 > s2:
            return f"Jugador 1 lidera: {s1} vs {s2}"
        if s2 > s1:
            return f"Jugador 2 lidera: {s2} vs {s1}"
        return f"Empate! {s1} pts c/u"

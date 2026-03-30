import pygame
from pacman.constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE
from pacman.game import Game


def main():
    pygame.init()
    pygame.display.set_caption(TITLE)
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    Game(screen).run()
    pygame.quit()


if __name__ == "__main__":
    main()

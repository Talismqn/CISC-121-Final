import pygame
import dataclasses
from pygame import Vector2, Color
from shapely import Polygon
from random import randint

class Plate:
    def __init__(self, center: tuple, size: tuple):
        self.center = Vector2(center)
        self.rect = pygame.Rect(self.center[0] - size[0] / 2, self.center[1] - size[1] / 2, size[0], size[1])
        self.surface = pygame.Surface(size, pygame.SRCALPHA)
        self.surface.fill((0, 0, 0, 0))

    def draw(self, screen: pygame.Surface):
        pygame.draw.circle(screen, Color("grey"), self.center, self.rect.width / 2)
        screen.blit(self.surface, self.rect.topleft)

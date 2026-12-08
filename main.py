import pygame
from pygame import Color, Vector2
from shapes import Polygon, Plate, line_segment_intersection
from enum import Enum

# pygame setup
pygame.init()
screen = pygame.display.set_mode((1280, 720))
w = screen.get_width() * 0.01
h = screen.get_height() * 0.01
pygame.display.set_caption("a rather unfair way to split pizza among a group")
# pygame.display.set_icon()
clock = pygame.time.Clock()
running = True

class Constants(Enum):
    FPS = 60
    GRAVITY = 6

# Variables
slice_slope = Vector2(0, 0)
slice_line = pygame.mouse.get_pos() - slice_slope * 150 * w, pygame.mouse.get_pos() + slice_slope * 150 * w

plate = Plate(
    center=(w * 50, h * 40),
    size=(h * 60, h * 60),
)

pizza: list[Polygon] = [
    Polygon([
        (plate.rect.left + w * 7, plate.rect.top + w * 7),
        (plate.rect.right - w * 7, plate.rect.top + w * 7),
        (plate.rect.right - w * 7, plate.rect.bottom - w * 7),
        (plate.rect.left + w * 7, plate.rect.bottom - w * 7)
    ])
]

while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                print("left click")

                for polygon in pizza:
                    for line in polygon.get_all_side_lines():
                        intersection = line_segment_intersection(slice_line, line)
                        if intersection is not None:
                            print(f"Line intersection: {intersection}")

            if event.button == 3:
                print("right click")

                print(pizza[0].get_all_side_lines())


    # fill the screen with a color to wipe away anything from last frame
    screen.fill((55, 55, 55))

    plate.draw(screen)
    for polygon in pizza:
        polygon.draw(screen)

    # draw line between mouse and center of plate
    if (Vector2(plate.center) - pygame.mouse.get_pos()) != Vector2(0, 0):
        slice_slope = (Vector2(plate.center) - pygame.mouse.get_pos()).normalize()
    slice_line = pygame.mouse.get_pos() - slice_slope * 150 * w, pygame.mouse.get_pos() + slice_slope * 150 * w
    pygame.draw.line(screen, Color(0, 100, 255), slice_line[0], slice_line[1], 3)

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(Constants.FPS.value)

pygame.quit()

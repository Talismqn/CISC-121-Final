import pygame
from pygame import Vector2
from pygame.color import Color

pygame.init()

# while pygame is awesome with rects, it doesn't have ANYTHING for polygons.
# it can draw polygons! but it doesn't have pygame.polygon.Polygon the same way it has pygame.rect.Rect.
# and yet, we ball.

class Vertex:
    def __init__(self, pos: tuple = (0, 0)):
        self.pos: tuple[int, int] = pos

class Polygon:
    def __init__(self, corners: list[tuple], colour: tuple[int, int, int] = (255, 255, 255)):
        self.vertices = [Vector2(pos) for pos in corners]
        self.colour = Color(colour)
        self.surface = pygame.Surface

    def draw(self, screen: pygame.Surface):
        pygame.draw.polygon(screen, self.colour, [pos for pos in self.vertices])

        self.draw_lines(screen)

    def draw_lines(self, screen: pygame.Surface):
        for line in self.get_all_side_lines():
            pygame.draw.line(screen, (0, 0, 0), line[0], line[1], 3)

    def is_valid_side(self, start: int, end: int):
        # not sure how to explain this without an example.
        # ex. say you have a square with the topleft corner being 0, the topright being 1, bottomright being 2, bottomleft being 3.
        # this function returns false if you try to find the "line" between corners 0 and 2. because that's not a line
        return (start - end) % len(self.vertices) == 1 or -(start - end) % len(self.vertices) == 1

    def get_side_line(self, start: int, end: int):
        # returns the start/end points of a line, in the form of ((x1,y1), (x2,y2))
        if not self.is_valid_side(start, end):
            print("kill yourself thats not a valid side. im going to crash now")
            return None

        return self.vertices[start], self.vertices[end]

    def get_all_side_lines(self):
        lines = []

        for i in range(len(self.vertices)):
            if self.is_valid_side(i, (i+1) % len(self.vertices)):
                lines.append(self.get_side_line(i, (i+1) % len(self.vertices)))

        return lines


    def slice(self, parent: list, intersect_points: list[tuple], screen: pygame.Surface):
        if not parent.__contains__(self):
            print("AHHH")
            return

        # for now, just draw a line between the intersect points
        pygame.draw.line(screen, Color(255, 0, 0), intersect_points[0], intersect_points[1], 2)

    def slice_recursion(self):
        pass

class Plate:
    def __init__(self, center: tuple, size: tuple):
        self.center = Vector2(center)
        self.rect = pygame.Rect(self.center[0] - size[0] / 2, self.center[1] - size[1] / 2, size[0], size[1])
        self.surface = pygame.Surface(size, pygame.SRCALPHA)
        self.surface.fill((0, 0, 0, 0))

    def draw(self, screen: pygame.Surface):
        pygame.draw.circle(screen, Color("grey"), self.center, self.rect.width / 2)
        screen.blit(self.surface, self.rect.topleft)

def line_segment_intersection(line1: tuple[Vector2, Vector2], line2: tuple[Vector2, Vector2]):
    (x1, y1), (x2, y2) = line1
    (x3, y3), (x4, y4) = line2

    denominator = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)

    # if denominator = 0 then the lines have no POI. this should not happen
    if denominator == 0:
        print("This should never happen")
        return None

    # whatever. go my linear algebra
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denominator
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denominator

    # Check if the intersection falls within both line segments (0 <= t <= 1 and 0 <= u <= 1)
    if 0 <= t <= 1 and 0 <= u <= 1:
        intersect_x = x1 + t * (x2 - x1)
        intersect_y = y1 + t * (y2 - y1)
        return Vector2(intersect_x, intersect_y)

    # otherwise they dont intersect
    return None

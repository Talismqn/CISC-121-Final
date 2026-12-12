import pygame
from random import randint
from pygame import Vector2
from pygame.color import Color

# -- READ ME --
# this is old code that is not used in the final product. i'm keeping it here as proof of process
# i originally didn't know Shapely existed as a library, so i was trying to do all the polygon math myself.
# this didn't go well lol. the idea fell apart when i had to split a polygon into two.

pygame.init()

# while pygame is awesome with rects, it doesn't have ANYTHING for polygons.
# it can draw polygons! but it doesn't have pygame.polygon.Polygon the same way it has pygame.rect.Rect,
# so i kind of have to do all the polygon math myself.
# and yet, we ball.

class Vertex:
    def __init__(self, pos: tuple = (0, 0)):
        self.pos: tuple[int, int] = pos

class Polygon:
    def __init__(self, corners: list[tuple], colour: tuple[int, int, int] = (255, 255, 255)):
        self.vertices = [Vector2(pos) for pos in corners]
        self.colour = Color(colour)
        self.surface = pygame.Surface
        self.new_poly = []

    def draw(self, screen: pygame.Surface):
        pygame.draw.polygon(screen, self.colour, [pos for pos in self.vertices])

        self.draw_lines(screen)

    def draw_lines(self, screen: pygame.Surface):
        for line in self.get_all_side_lines():
            pygame.draw.line(screen, Color(0, 0, 0), line[0], line[1], 3)

    def is_valid_side(self, start: int, end: int):
        # not sure how to explain this without an example.
        # ex. say you have a square with the topleft corner being 0, the topright being 1, bottomright being 2, bottomleft being 3.
        # this function returns false if you try to find the "line" between corners 0 and 2. because that's not a line
        return (start - end) % len(self.vertices) == 1 or -(start - end) % len(self.vertices) == 1

    def get_side_line(self, start: int, end: int):
        # returns the start/end points of a line, in the form of ((x1,y1), (x2,y2))

        assert self.is_valid_side(start, end), "kill yourself thats not a valid side. im going to crash now"

        return self.vertices[start], self.vertices[end]

    def get_all_side_lines(self):
        lines = []

        for i in range(len(self.vertices)):
            if self.is_valid_side(i, (i+1) % len(self.vertices)):
                lines.append(self.get_side_line(i, (i+1) % len(self.vertices)))

        return lines

    def slice(self, parent: list, intersect_points: tuple):
        if not parent.__contains__(self):  # this should never happen why would it even
            print("AHHH")
            return

        print(f"Intersect points for this polygon: {intersect_points}")
        if len(intersect_points) < 2:
            return

        # ok im pretty proud of myself for figuring this out check out this RECURSIVE FUNCTION ⚠ ⚠ ⚠
        self.new_poly = []
        self.slice_recursion(0, intersect_points)
        print(self.new_poly)

        # remove the original polygon from the list. get rid of it! despicable me goodbye gif
        parent.append(Polygon(self.new_poly, (randint(0, 255), randint(0, 255), randint(0, 255))))
        parent.remove(self)

    def slice_recursion(self, i: int, slice_points: tuple):
        """
            start at the first vertex of the original polygon, where i is its index in self.vertices.
            if this vertex is already in new_poly, stop; it means we've looped all the way around the original polygon. (base case)

            otherwise:
            1. add the current vertex to new_poly.
            2. check if the line made by slice_points intersects with the line made by this vertex and the next one.
                                                                    i.e. the line made by self.vertices[i] and self.vertices[i+1].
                if it does:
                3a. add the intersect point to new_poly. then find the *other* point in slice_points. (the one that wasn't just added)
                4a. add that point to new_poly. (this order matters) then find the next point that would come after the second intersect point.
                5a. RECURSIVE STEP: repeat this process with that point.

                if there is no intersection:
                3b. RECURSIVE STEP: repeat this process with the next point in self.vertices. (i+1)
        """

        # base case
        if self.new_poly.__contains__(self.vertices[i]):
            print("Base case")
            return

        # 1.
        self.new_poly.append(self.vertices[i])
        # 2.
        inter = line_segment_intersection(slice_points, (self.vertices[i], self.vertices[(i+1) % len(self.vertices)]))
        print(inter is None)
        if inter is None:
            # 3b.
            self.slice_recursion((i + 1) % len(self.vertices), slice_points)
        else:
            # 3a.
            self.new_poly.append(inter)
            # 4a.
            if inter == slice_points[0]: other = slice_points[1]
            else: other = slice_points[0]
            self.new_poly.append(other)
            print(other)

            next_vertex = self.slice_recursion_find_next_point(other)
            self.slice_recursion(next_vertex, slice_points)


    def slice_recursion_find_next_point(self, intersect_point: Vector2):
        """
            iterate through the vertices of the original polygon.
            if intersect_point is on the line made by self.vertices[i] and self.vertices[i+1],
            return [i+1].
            otherwise, print an error and return None, which should never happen.
        """

        for i in range(len(self.vertices)):
            assert self.is_valid_side(i, (i+1) % len(self.vertices))

            print(f"checking the line made by {i} and {(i+1) % len(self.vertices)}")
            if is_on_line(intersect_point, self.vertices[i], self.vertices[(i+1) % len(self.vertices)]):
                return (i+1) % len(self.vertices)

        print("THIS SHOULD NEVER HAPPEN WHAT THE FUCK DID YOU DO")
        return -1 % len(self.vertices)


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
    u1, u2 = line1
    v1, v2 = line2
    # (x3, y3), (x4, y4) = line2

    denominator = (u1.x - u2.x) * (v1.y - v2.y) - (u1.y - u2.y) * (v1.x - v2.x)

    # if denominator = 0 then the lines have no POI. this should not happen
    if denominator == 0:
        print("This should never happen how did you make this happen")
        return None

    # whatever. go my linear algebra
    t = ((u1.x - v1.x) * (v1.y - v2.y) - (u1.y - v1.y) * (v1.x - v2.x)) / denominator
    u = -((u1.x - u2.x) * (u1.y - v1.y) - (u1.y - u2.y) * (u1.x - v1.x)) / denominator  # (u1.y - y3) - (y1 - y2) * (x1 - x3)) / denominator

    # make sure the intersection actually happens on the line segment of the shape
    if 0 <= u <= 1:  # and 0 <= t <= 1
        intersect_x = u1.x + t * (u2.x - u1.x)
        intersect_y = u1.y + t * (u2.y - u1.y)
        return Vector2(intersect_x, intersect_y)

    # otherwise they dont intersect
    return None

def is_on_line(point: Vector2, start: Vector2, end: Vector2):
    return Vector2.distance_to(start, point) + Vector2.distance_to(point, end) == Vector2.distance_to(start, end)

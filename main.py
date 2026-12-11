import pygame
import shapely.coordinates
from pygame import Vector2, Color
from shapely import Polygon, LineString, Point
from shapely.ops import split
from shapely.affinity import translate
from shapes import Plate

# pygame setup
pygame.init()
screen = pygame.display.set_mode((1280, 720))
w = screen.get_width() * 0.01
h = screen.get_height() * 0.01
pygame.display.set_caption("metal gear rising: revengeance")
# pygame.display.set_icon()
clock = pygame.time.Clock()
fps = 60
running = True

# variables to be set during runtime
slice_dir = Vector2(1, 1)
slice_line = None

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


def split_and_separate(polygon: Polygon, separator: LineString, gap: int = 2):
    """
    split a polygon into two based on a straight line, then nudge them apart slightly based on the separator line.
    returns a list containing the two new polygons.
    """
    assert len(separator.coords) == 2, "i dont even know how you'd manage to fuck this up"

    # split into pieces
    pieces = list(split(polygon, separator).geoms)

    # get the normal vector of the separator line (perpendicular to the line) (go my linear algebra)
    direction = Vector2(separator.coords[1]) - Vector2(separator.coords[0])
    normal = Vector2(-direction.y, direction.x).normalize() * gap

    assert 0 < len(pieces) <= 2, f"polygon was incorrectly split into {len(pieces)} pieces"
    if len(pieces) == 1:  # if the piece was not split by the line
        return pieces
    new_pieces = []

    '''for i, piece in enumerate(pieces):
        assert type(piece) is Polygon
        temp = i * 2 - 1  # transforms the (0, 1) enumerate into (-1, 1)
        # print(f"-- {temp} --")
        # print(list(piece.exterior.coords))
        new_piece = translate(piece, normal.x * -temp, normal.y * -temp)
        # print(list(new_piece.exterior.coords))
        new_pieces.append(new_piece)'''

    for piece in pieces:
        assert type(piece) is Polygon
        # splitting polygons doesn't guarantee what order they're listed in,
        # so we need to do some extra math to figure out which direction to separate them in.

        # find the vector from any point on the slice line to the center of the piece.
        # it doesn't matter which point on the line we use, so i use the start point.
        separator_to_piece = Vector2(piece.centroid.x, piece.centroid.y) - Vector2(separator.coords[0])

        # dot product tells us which side of the line the piece is on
        if separator_to_piece.dot(normal) >= 0:
            side = 1
        else:
            side = -1

        new_piece = translate(piece, normal.x * gap * side, normal.y * gap * side)
        new_pieces.append(new_piece)

    return (piece for piece in new_pieces)


while running:
    # poll for events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                assert slice_line is not None, "how"

                new_pizza = []
                for poly in pizza:
                    # print(poly)
                    separated = split_and_separate(poly, slice_line)
                    for new_poly in separated:
                        new_pizza.append(new_poly)

                pizza = new_pizza.copy()
                # print(pizza)
                print(f"split the pizza into {len(pizza)} pieces")

            elif event.button == 3:
                print(f"total area: {sum(poly.area for poly in pizza)}")

    screen.fill((25, 25, 25))
    plate.draw(screen)

    for poly in pizza:
        pygame.draw.polygon(screen, Color(150, 150, 150), list(poly.exterior.coords))
        pygame.draw.polygon(screen, Color(0, 0, 0), list(poly.exterior.coords), 3)

    # draw slice line
    """
        creating a LineString requires a direction, a point on the line, and a length.
        plate.center will always be a point on the line; in fact, it will always be the center of the line.
        the length is arbitrary, and can be whatever as long as it reaches across the whole polygon.
    """
    if (Vector2(plate.center) - pygame.mouse.get_pos()) != Vector2(0, 0):
        slice_dir = (plate.center - pygame.mouse.get_pos()).normalize()
        if slice_dir.x < 0:
            slice_dir *= -1
        if slice_dir.y > slice_dir.x:  # i don't know why this is necessary, but the gap is the wrong direction only when slice_dir.y > slice_dir.x. so this fixes that. i guess.
            slice_dir *= -1
    # the slice line will always have plate.center as a point on the line
    slice_line = LineString([
        Point(plate.center + slice_dir * 100 * w),
        Point(plate.center - slice_dir * 100 * w)
    ])

    pygame.draw.line(screen, Color(0, 100, 255), slice_line.coords[0], slice_line.coords[1], 3)

    # update the screen
    pygame.display.flip()
    clock.tick(fps)

pygame.quit()

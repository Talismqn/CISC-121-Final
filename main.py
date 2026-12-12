import pygame
from pygame import Vector2, Color, mixer
from shapely import Polygon, LineString, Point
from shapely.ops import split
from shapely.affinity import translate, scale
from shapes import Plate
from quick_sort import quick_sort
import gui

# pygame setup
pygame.init()
mixer.init()
screen = pygame.display.set_mode((1280, 720))
w = screen.get_width() * 0.01
h = screen.get_height() * 0.01
pygame.display.set_caption("Polygon Cutter!")
pygame.display.set_icon(pygame.image.load("icon.png"))
clock = pygame.time.Clock()
fps = 60
running = True

# default fonts (i only ended up using the one lol)
fsb = "freesansbold.ttf"

# sound effects
sound_ui = mixer.Sound("audio/Button Click 1.wav")
sound_slice = mixer.Sound("audio/Knife Attack Slash.wav")
sound_slice.set_volume(0.7)

# slicing variables
slice_dir = Vector2(1, 1)
slice_dir_smoothing = 0.2
slice_line = LineString([(0, 0), (1, 0)])
slices = 0
intervention = False
alt_slice_mode = False

plate = Plate(
    center=(w * 25, h * 50),
    size=(h * 60, h * 60),
)

base_square = Polygon([
    (plate.rect.left + w * 7, plate.rect.top + w * 7),
    (plate.rect.right - w * 7, plate.rect.top + w * 7),
    (plate.rect.right - w * 7, plate.rect.bottom - w * 7),
    (plate.rect.left + w * 7, plate.rect.bottom - w * 7)
])

base_hexagon = Polygon([
    (plate.rect.left + w * 12, plate.rect.top + w * 6),
    (plate.rect.right - w * 12, plate.rect.top + w * 6),
    (plate.rect.right - w * 5, plate.rect.centery),
    (plate.rect.right - w * 12, plate.rect.bottom - w * 6),
    (plate.rect.left + w * 12, plate.rect.bottom - w * 6),
    (plate.rect.left + w * 5, plate.rect.centery),
])

starting_poly = base_square
largest_poly = starting_poly
largest_index = -1
smallest_poly = starting_poly
smallest_index = -1

pizza: list[Polygon] = [Polygon(starting_poly.exterior.coords)]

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

    for piece in pieces:
        assert type(piece) is Polygon
        # splitting polygons doesn't guarantee what order they're listed in,
        # so we need to do some extra math to figure out which direction to separate them in.

        # find the vector from any point on the slice line to the centre of the piece.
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

def get_slice_line(alt: bool = False):
    """
    creating a LineString requires a direction, a point on the line, and a length.
    the length is arbitrary, and can be whatever as long as it reaches across the whole polygon.
    """
    global slice_line, slice_dir, slice_dir_smoothing

    if alt:
        mouse_pos = pygame.mouse.get_pos()
        mouse_rel = pygame.mouse.get_rel()  # where the mouse moved relative to where it was last frame

        # avoid updating the slice line over small changes to prevent things from getting jittery
        if Vector2(mouse_rel).length() < 1.5:
            return

        # more smoothing because it was so friggin choppy before i added this it looked horrible
        raw_dir = Vector2(mouse_rel).normalize()
        slice_dir = slice_dir.lerp(raw_dir, slice_dir_smoothing).normalize()

        # print(slice_line)
        slice_line = LineString([
            Point(mouse_pos + slice_dir * 200 * w),
            Point(mouse_pos - slice_dir * 200 * w)
        ])

    else:
        if (Vector2(plate.center) - pygame.mouse.get_pos()) != Vector2(0, 0):
            slice_dir = (plate.center - pygame.mouse.get_pos()).normalize()
            if slice_dir.x < 0:
                slice_dir *= -1
            if slice_dir.y > slice_dir.x:  # i don't know why this is necessary, but the gap is the wrong direction only when slice_dir.y > slice_dir.x. so this fixes that. i guess.
                slice_dir *= -1
        # the slice line will always have plate.center as a point on the line
        slice_line = LineString([
            Point(plate.center + slice_dir * 200 * w),
            Point(plate.center - slice_dir * 200 * w)
        ])

def check_for_button():
    # checks if a button is hovered over. if a button is hovered over, skip the slice step and execute the button's function.
    global panels

    for panel in panels:
        for child in panel.children:
            if type(child) is gui.Button:
                if child.hovered:
                    if child.function is not None:
                        child.function()
                    else:
                        print("Clicked a button, but it had no function attached to it")  # doesn't happen anymore
                    sound_ui.play()
                    return True  # skips the slice step

    return False

def do_slice(cancel):
    global pizza, slices, intervention
    if cancel or intervention:
        return  # why does python underline my shit when i do "if cancel: return" on the same line that's so stupid. what if i like it that way. idk how to turn it off :(

    assert slice_line is not None, "how"

    new_pizza = []
    for poly in pizza:
        # print(poly)
        separated = split_and_separate(poly, slice_line)
        for new_poly in separated:
            new_pizza.append(new_poly)

    pizza = new_pizza.copy()
    # print(pizza)

    slices += 1
    print(f"split the pizza into {len(pizza)} pieces")

    # update ui label values
    label_piece_count.set_text(f"Parts: {len(pizza)}")
    if len(pizza) > 2000:
        label_status_title.set_text("This is an intervention")
        label_piece_count.set_text(f"No more cutter for you (reset to start again)")
        intervention = True
    elif len(pizza) > 1500:
        label_status_title.set_text("It's lagging dude. Stop")
    elif len(pizza) > 750:
        label_status_title.set_text("What did the polygon do to you?")
    elif len(pizza) > 300:
        label_status_title.set_text("Okay I think you can stop now")

    sound_slice.play()

    # update analysis chart
    analyze()

def reset():
    global pizza, slices, intervention, panels, largest_poly, largest_index, smallest_poly, smallest_index
    pizza = [Polygon(starting_poly.exterior.coords)]
    slices = 0
    intervention = False

    # update ui label values
    label_status_title.set_text("Cut the Polygon!")
    label_piece_count.set_text(f"Parts: {len(pizza)}")

    largest_poly = starting_poly
    largest_index = -1
    smallest_poly = starting_poly
    smallest_index = -1

    panels = [
        panel_status,
        panel_results_0
    ]

    print("successfully reset")

def reset_square():
    global starting_poly
    if starting_poly == base_square:
        return
    starting_poly = base_square
    reset()

def reset_hex():
    global starting_poly
    if starting_poly == base_hexagon:
        return
    starting_poly = base_hexagon
    reset()

def analyze():
    global panel_largest, panel_results_1, largest_poly, largest_index, smallest_index, smallest_poly

    if panels.__contains__(panel_results_0):
        panels.remove(panel_results_0)
        panels.append(panel_results_1)

    pizza_areas = list(enumerate([poly.area for poly in pizza]))
    quick_sort(pizza_areas)
    largest_poly = Polygon(pizza[pizza_areas[-1][0]].exterior.coords)
    largest_index = pizza_areas[-1][0]
    smallest_index = pizza_areas[0][0]
    smallest_poly = pizza[smallest_index]

    # update statistics label
    if round(largest_poly.area) > 0:
        label_stats_largest_area.set_text(f"- Largest Area: {round(largest_poly.area)} pixels")
    else:
        label_stats_largest_area.set_text(f"- Largest Area: <1 pixels")
    if round(smallest_poly.area) > 0:
        label_stats_smallest_area.set_text(f"- Smallest Area: {round(smallest_poly.area)} pixels")
    else:
        label_stats_smallest_area.set_text(f"- Smallest Area: <1 pixels")
    label_stats_average_area.set_text(f"- Average Area: {round(sum(poly.area for poly in pizza) / len(pizza), 2)} pixels")

    # scale down the polygon showcase to fit in the panel
    largest_poly = scale(largest_poly, 5, 5)
    while largest_poly.bounds[3] - largest_poly.bounds[1] > panel_largest.surface.get_height() * 0.7 or largest_poly.bounds[2] - largest_poly.bounds[0] > panel_largest.surface.get_width() * 0.7:
        largest_poly = scale(largest_poly, 0.95, 0.95)

    # dest is where the bottom-middle of the polygon should go.
    dest = (panel_largest.position[0] + panel_results_1.position[0] + panel_largest.surface.get_width() / 2, panel_largest.position[1] + panel_results_1.position[1] + panel_results_1.surface.get_height() - h * 13)
    largest_poly = translate(largest_poly, dest[0] - largest_poly.centroid.x, dest[1] - largest_poly.bounds[3])

# --- Status Panel ---
label_status_title = gui.Label(position=(w * 21, h * 5), text=(fsb, 30, "Cut the Polygon!", Color(0, 0, 0)))
label_piece_count = gui.Label(position=(w * 21, h * 11), text=(fsb, 20, f"Parts: {len(pizza)}", Color(0, 0, 0)))
label_controls_0 = gui.Label(position=(w * 1, h * 17), text=(fsb, 24, "Controls:", Color(0, 0, 0)), align="midleft")
label_controls_1 = gui.Label(position=(w * 1, h * 22), text=(fsb, 18, "Left Click: Slice", Color(0, 0, 0)), align="midleft")
label_controls_2 = gui.Label(position=(w * 1, h * 26), text=(fsb, 18, "Right Click: Change mode (Current: Static)", Color(0, 0, 0)), align="midleft")

button_reset = gui.Button(parent=None, colour=Color(175, 125, 125), surface=pygame.Surface((w * 12, h * 7)), position=(w * 1, h * 30), border=2, rounded=3, text=(fsb, 18, "Reset", Color(0, 0, 0)), function=reset)
button_square = gui.Button(parent=None, colour=Color(125, 150, 175), surface=pygame.Surface((w * 12, h * 7)), position=(w * 14, h * 30), border=2, rounded=3, text=(fsb, 18, "Square", Color(0, 0, 0)), function=reset_square)
button_hex = gui.Button(parent=None, colour=Color(125, 175, 150), surface=pygame.Surface((w * 12, h * 7)), position=(w * 27, h * 30), border=2, rounded=3, text=(fsb, 18, "Hexagon", Color(0, 0, 0)), function=reset_hex)

panel_status = gui.Panel(screen, colour=Color(175, 175, 175, 200), position=(w * 50, h * 5), surface=pygame.Surface((w * 42, h * 40), pygame.SRCALPHA), rounded=0, border=0, children=[
    label_status_title,
    label_piece_count,
    label_controls_0, label_controls_1, label_controls_2,
    button_reset, button_square, button_hex
])

# --- Analysis Panels ---
label_results_title = gui.Label(position=(w * 21, h * 4), text=(fsb, 30, "Analysis", Color(0, 0, 0)))
label_results_info_0 = gui.Label(position=(w * 21, h * 13), text=(fsb, 18, "Make a cut to start the analysis!", Color(40, 40, 40)))
label_results_info_1 = gui.Label(position=(w * 21, h * 17), text=(fsb, 18, "Data about your polygonal atrocity will be shown here,", Color(40, 40, 40)))
label_results_info_2 = gui.Label(position=(w * 21, h * 21), text=(fsb, 18, "including a display of the largest piece.", Color(40, 40, 40)))

# panel that appears before any analysis happens
panel_results_0 = gui.Panel(screen, colour=Color(175, 175, 175, 200), position=(w * 50, h * 50), surface=pygame.Surface((w * 42, h * 40), pygame.SRCALPHA), rounded=0, border=0, children=[
    label_results_title,
    label_results_info_0,
    label_results_info_1,
    label_results_info_2,
])

label_stats_title = gui.Label(position=(w * 9, h * 2.5), text=(fsb, 18, "Polygon Statistics", Color(255, 255, 255)))
label_stats_total_area = gui.Label(position=(w * 0.5, h * 8), text=(fsb, 16, f"- Total Area: {round(sum(poly.area for poly in pizza))} pixels", Color(255, 255, 255)), align="midleft")
label_stats_largest_area = gui.Label(position=(w * 0.5, h * 12), text=(fsb, 16, f"- Largest Area: {round(largest_poly.area)} pixels", Color(255, 255, 255)), align="midleft")
label_stats_smallest_area = gui.Label(position=(w * 0.5, h * 16), text=(fsb, 16, f"- Smallest Area: {round(smallest_poly.area)} pixels", Color(255, 255, 255)), align="midleft")
label_stats_average_area = gui.Label(position=(w * 0.5, h * 20), text=(fsb, 15, f"- Average Area: {round(sum(poly.area for poly in pizza) / len(pizza), 1)} pixels", Color(255, 255, 255)), align="midleft")

# stats panel
panel_stats = gui.Panel(parent=None, position=(w * 1, h * 8), surface=pygame.Surface((w * 19, h * 31), pygame.SRCALPHA), colour=Color(0, 0, 0, 200), children=[
    label_stats_title,
    label_stats_total_area,
    label_stats_largest_area,
    label_stats_smallest_area,
    label_stats_average_area
])

label_largest_title = gui.Label(position=(w * 10, h * 2.5), text=(fsb, 18, "Largest Piece", Color(255, 255, 255)))

# largest piece panel
panel_largest = gui.Panel(parent=None, position=(w * 21, h * 8), surface=pygame.Surface((w * 20, h * 31), pygame.SRCALPHA), colour=Color(0, 0, 0, 140), children=[
    label_largest_title,
])

# the actual analysis panel
panel_results_1 = gui.Panel(screen, colour=Color(175, 175, 175, 200), position=(w * 50, h * 50), surface=pygame.Surface((w * 42, h * 40), pygame.SRCALPHA), rounded=0, border=0, children=[
    label_results_title,
    panel_stats,
    panel_largest
])

panels: list = [
    panel_status,
    panel_results_0
]

while running:
    # poll for events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # left click
                do_slice(check_for_button())

            elif event.button == 3:  # right click
                alt_slice_mode = not alt_slice_mode
                sound_ui.play()
                print("switched slice modes")

                if alt_slice_mode:
                    label_controls_2.set_text("Right Click: Change mode (Current: Free)")
                else:
                    label_controls_2.set_text("Right Click: Change mode (Current: Static)")


    screen.fill((75, 75, 75))
    plate.draw(screen)

    for i in range(len(pizza)):
        poly = pizza[i]
        if i == largest_index:
            pygame.draw.polygon(screen, Color(100, 150, 100), list(poly.exterior.coords))
        elif i == smallest_index:
            pygame.draw.polygon(screen, Color(150, 100, 100), list(poly.exterior.coords))
        else:
            pygame.draw.polygon(screen, Color(150, 150, 150), list(poly.exterior.coords))
        pygame.draw.polygon(screen, Color(0, 0, 0), list(poly.exterior.coords), 3)

    if not intervention:
        # find and draw slice line
        get_slice_line(alt_slice_mode)

        if slice_line is not None:
            pygame.draw.line(screen, Color(0, 175, 255), slice_line.coords[0], slice_line.coords[1], 5)

    for element in panels:
        element.draw()
        if element.children.__contains__(panel_largest):
            if largest_poly is not None:
                # kind of a lazy implementation. sorry. this just directly draws a copy of the largest polygon where the "largest polygon" panel is
                assert type(largest_poly) is Polygon
                pygame.draw.polygon(screen, Color(100, 150, 100), list(largest_poly.exterior.coords))
                pygame.draw.polygon(screen, Color(0, 0, 0), list(largest_poly.exterior.coords), 3)

    # update the screen
    pygame.display.flip()
    clock.tick(fps)

pygame.quit()

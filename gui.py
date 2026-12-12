import pygame
from pygame import Color, Surface

# this code is admittedly kind of messy.
# works, though.

class Panel:  # base class for all ui elements (except label). can have a border, a fill, or neither.
    def __init__(self, parent: Surface | None, surface: Surface = Surface((100, 100), pygame.SRCALPHA), position: tuple = (0, 0), colour: Color = Color(0, 0, 0, 0), border: int = 0, rounded: int = 0,
                 children=None):
        if children is None:
            children = []
        self.parent = parent
        self.children = children
        self.surface = surface
        self.colour = colour
        self.position = position
        self.border = border
        self.rounded = rounded

    def draw(self, parent=None):
        self.surface.fill(self.colour)  # clear the surface
        if self.border:
            pygame.draw.rect(self.surface, Color(0, 0, 0), self.surface.get_rect(), self.border, self.rounded)
        for child in self.children:
            child.draw(self)
        if self.parent:
            self.parent.blit(self.surface, self.position)
        elif parent is not None:
            assert type(parent) is Panel
            parent.surface.blit(self.surface, self.position)

class Label:  # a basic text object to be added as a child to panels. text parameter is in format [fontname, size, value, colour]. text is set so "position" is at the midleft.
    def __init__(self, position: tuple = (0, 0), text: tuple[str, int, str, Color] = ("freesansbold.ttf", 24, "placeholder", Color(0, 0, 0)), align: str = "center"):
        self.colour = text[3]
        self.align = align
        self.position = position
        self.font = pygame.font.Font(text[0], text[1])
        self.text = self.font.render(text[2], True, self.colour)
        self.text_rect = self.text.get_rect()
        self.set_pos(self.align, position)

    def draw(self, parent: Panel):
        parent.surface.blit(self.text, self.text_rect.topleft)

    def set_text(self, value: str):
        self.text = self.font.render(value, True, self.colour)
        self.text_rect = self.text.get_rect()
        self.set_pos(self.align, self.position)

    def set_pos(self, align, position):
        assert self.text_rect is not None
        if align == "midleft":
            self.text_rect.midleft = position
        elif align == "midright":
            self.text_rect.midright = position
        elif align == "topleft":
            self.text_rect.topleft = position
        else:
            self.text_rect.center = position

class TextPanel(Panel):  # panel with a text centered in it.
    def __init__(self, parent: Surface | None, surface: Surface = Surface((100, 100), pygame.SRCALPHA), position: tuple = (0, 0), colour: Color = Color(0, 0, 0, 0), border: int = 0, rounded: int = 0,
                 children=None, text: tuple[str, int, str, Color] = ("freesansbold.ttf", 24, "placeholder", Color(0, 0, 0))):
        # text parameter is in format [fontname, size, value, colour]
        Panel.__init__(self, parent, surface, position, colour, border, rounded, children)
        font = pygame.font.Font(text[0], text[1])
        self.text = font.render(text[2], True, text[3])
        self.text_rect = self.text.get_rect()
        self.text_rect.center = (int(self.surface.get_width() / 2), int(self.surface.get_height() / 2))

    def draw(self, parent=None):
        self.surface.fill(self.colour)  # clear the surface
        if self.border:
            pygame.draw.rect(self.surface, Color(0, 0, 0), self.surface.get_rect(), self.border, self.rounded)
        self.surface.blit(self.text, self.text_rect.topleft)
        if self.parent:
            self.parent.blit(self.surface, self.position)
        elif parent is not None:
            assert type(parent) is Panel
            parent.surface.blit(self.surface, self.position)

class Button(TextPanel):
    def __init__(self, parent: Surface | None, surface: Surface = Surface((100, 100), pygame.SRCALPHA), position: tuple = (0, 0), colour: Color = Color(150, 150, 150), border: int = 0, rounded: int = 0,
                 children=None, text: tuple[str, int, str, Color] = ("freesansbold.ttf", 24, "placeholder", Color(0, 0, 0)), function=None):
        TextPanel.__init__(self, parent, surface, position, colour, border, rounded, children, text)
        self.function = function
        self.colour_hovered = colour.correct_gamma(0.8)
        self.rect = self.surface.get_rect()
        self.hovered = False

    def draw(self, parent=None):
        self.update(parent)

        TextPanel.draw(self)
        if parent is not None:
            assert type(parent) is Panel
            parent.surface.blit(self.surface, self.position)

    def update(self, parent=None):
        # get the absolute position/rect of the button relative to the WINDOW (self.position is relative to its parent)
        if parent is not None:
            assert type(parent) is Panel
            absolute_pos = (self.position[0] + parent.position[0], self.position[1] + parent.position[1])
        else: absolute_pos = self.position

        # check if the mouse is hovered over this button
        abs_rect = self.rect.copy()
        abs_rect.topleft = absolute_pos
        mouse = pygame.mouse.get_pos()

        self.hovered = abs_rect.collidepoint(mouse)

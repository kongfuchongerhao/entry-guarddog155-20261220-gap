"""A guard dog who is very bad at his job, in one wordless picture.

Rendered with PIL on a canvas twice the final size, then shrunk to
1024x1024 so the outlines come out smooth. The joke is all staging:
the dog beams at the viewer, thumb up, torch trained on the cookie
jar -- while the raccoon beside the jar stuffs its cheeks. Nothing
in the frame carries lettering.
"""

import math
import os

from PIL import Image, ImageDraw

# Everything below is specified in final-image coordinates; SCALE
# converts them onto the oversampled canvas. Drawing at 2x and
# shrinking with LANCZOS is what keeps the thick outlines from
# stair-stepping -- PIL's own shapes have no anti-aliasing.
SCALE = 2
SIDE = 1024

canvas = Image.new("RGB", (SIDE * SCALE, SIDE * SCALE), (247, 227, 184))
pen = ImageDraw.Draw(canvas, "RGBA")

# Palette, grouped by who wears it.
OUTLINE = (58, 40, 28)
WALL_PALE = (247, 227, 184)
WALL_SHADE = (238, 205, 150)
FLOOR_WARM = (176, 116, 72)
FLOOR_DARK = (150, 94, 56)
CABINET = (94, 140, 140)
CABINET_DARK = (72, 112, 112)
WORKTOP = (250, 246, 238)
FUR = (232, 168, 92)
FUR_DARK = (196, 128, 62)
FUR_PALE = (250, 220, 172)
UNIFORM = (38, 54, 96)
BRASS = (245, 190, 60)
GREY = (128, 130, 138)
GREY_DARK = (74, 76, 86)
GREY_PALE = (214, 216, 222)
ROSE = (244, 130, 140)
CRIMSON = (214, 64, 64)
WHITE = (255, 255, 255)


def px(value):
    """One final-image coordinate onto the oversampled canvas."""
    return int(value * SCALE)


def bounds(left, top, right, bottom):
    return [px(left), px(top), px(right), px(bottom)]


def oval(left, top, right, bottom, fill, edge=None, edge_width=5):
    pen.ellipse(bounds(left, top, right, bottom), fill=fill, outline=edge,
                width=px(edge_width) if edge else 1)


def rounded(left, top, right, bottom, corner, fill, edge=None, edge_width=5):
    pen.rounded_rectangle(bounds(left, top, right, bottom),
                          radius=px(corner), fill=fill, outline=edge,
                          width=px(edge_width) if edge else 1)


def shape(points, fill, edge=None, edge_width=5):
    scaled = [(px(x), px(y)) for x, y in points]
    pen.polygon(scaled, fill=fill)
    if edge:
        pen.line(scaled + [scaled[0]], fill=edge, width=px(edge_width),
                 joint="curve")


def stroke(points, colour, width=6):
    pen.line([(px(x), px(y)) for x, y in points], fill=colour,
             width=px(width), joint="curve")


def curve(left, top, right, bottom, start, stop, colour, width=6):
    pen.arc(bounds(left, top, right, bottom), start, stop, fill=colour,
            width=px(width))


def kitchen():
    """Walls, floor, the night window and the wall cabinets."""
    # Alternating wallpaper stripes above the skirting line.
    for stripe in range(8):
        if stripe % 2 == 0:
            pen.rectangle(bounds(stripe * 128, 0, stripe * 128 + 64, 820),
                          fill=WALL_SHADE)
    # Floorboards, drawn as perspective-ish diagonals.
    pen.rectangle(bounds(0, 820, 1024, 1024), fill=FLOOR_WARM)
    for board_x in range(0, 1024, 128):
        stroke([(board_x, 820), (board_x - 60, 1024)], FLOOR_DARK, 4)
    stroke([(0, 820), (1024, 820)], FLOOR_DARK, 6)

    # Window, top-left: crescent moon and a scatter of stars.
    rounded(48, 48, 300, 320, 18, (30, 42, 84), OUTLINE, 7)
    stroke([(174, 48), (174, 320)], OUTLINE, 6)
    stroke([(48, 184), (300, 184)], OUTLINE, 6)
    oval(86, 84, 158, 156, (250, 240, 190))
    oval(116, 76, 176, 140, (30, 42, 84))
    for star_x, star_y in [(220, 90), (262, 140), (210, 250),
                           (110, 260), (256, 268)]:
        shape([(star_x, star_y - 12), (star_x + 4, star_y - 4),
               (star_x + 12, star_y), (star_x + 4, star_y + 4),
               (star_x, star_y + 12), (star_x - 4, star_y + 4),
               (star_x - 12, star_y), (star_x - 4, star_y - 4)],
              (250, 240, 190))

    # Wall cabinets, top-right; the right-hand door hangs open on
    # an empty dark shelf -- somebody got here first.
    rounded(560, 56, 990, 300, 14, CABINET, OUTLINE, 7)
    stroke([(775, 56), (775, 300)], CABINET_DARK, 6)
    rounded(584, 80, 751, 276, 10, None, CABINET_DARK, 5)
    rounded(799, 80, 966, 276, 10, (52, 70, 70), CABINET_DARK, 5)
    oval(726, 168, 748, 190, BRASS, OUTLINE, 4)
    shape([(966, 80), (1024, 130), (1024, 330), (966, 276)],
          CABINET_DARK, OUTLINE, 6)


def cookie(centre_x, centre_y, radius=26):
    """One choc-chip cookie; chip offsets scale with the radius."""
    oval(centre_x - radius, centre_y - radius,
         centre_x + radius, centre_y + radius, (216, 150, 84), OUTLINE, 5)
    for dx, dy in [(-0.4, -0.3), (0.35, -0.45), (0.1, 0.25),
                   (-0.45, 0.4), (0.5, 0.35)]:
        chip_x = centre_x + dx * radius
        chip_y = centre_y + dy * radius
        oval(chip_x - 5, chip_y - 5, chip_x + 5, chip_y + 5, (92, 54, 30))


def countertop():
    """The worktop run on the right, plus what is sitting on it."""
    rounded(500, 586, 1024, 640, 10, WORKTOP, OUTLINE, 7)
    pen.rectangle(bounds(524, 640, 1024, 980), fill=CABINET)
    pen.rectangle(bounds(524, 640, 1024, 980), outline=OUTLINE, width=px(7))
    for door_x in (560, 730, 900):
        rounded(door_x, 676, door_x + 140, 940, 12, None, CABINET_DARK, 6)
        oval(door_x + 58, 700, door_x + 82, 724, BRASS, OUTLINE, 4)

    # A wedge of cheese waits at the far end, untouched -- for now.
    shape([(936, 586), (1010, 586), (1010, 522)], (250, 200, 70),
          OUTLINE, 6)
    for hole_x, hole_y in [(982, 560), (996, 574), (962, 574)]:
        oval(hole_x, hole_y, hole_x + 14, hole_y + 14, (226, 168, 44))

    # The cookie jar, tipped on its side, lid off, contents escaping
    # in the raccoon's direction.
    oval(742, 452, 872, 586, (190, 225, 235, 200), OUTLINE, 7)
    oval(742, 452, 872, 586, None, WHITE, 3)
    rounded(700, 486, 752, 552, 10, (160, 200, 215), OUTLINE, 6)
    oval(668, 560, 716, 592, BRASS, OUTLINE, 5)
    for spill_x, spill_y in [(706, 574), (662, 584), (756, 580),
                             (806, 512), (842, 548)]:
        cookie(spill_x, spill_y, 24)


def raccoon():
    """The thief, mid-heist, cheeks at maximum capacity."""
    # Ringed tail curling up behind the body: six overlapping discs
    # alternating light and dark along a sine sway.
    for ring in range(6):
        along = ring / 5
        tail_x = 648 + 66 * math.sin(along * 2.2)
        tail_y = 560 - 150 * along
        oval(tail_x - 30, tail_y - 30, tail_x + 30, tail_y + 30,
             GREY if ring % 2 == 0 else GREY_DARK, OUTLINE, 5)

    # Body, pale belly and feet planted on the worktop.
    oval(560, 428, 720, 600, GREY, OUTLINE, 7)
    oval(596, 478, 684, 596, GREY_PALE)
    oval(566, 570, 626, 600, GREY_DARK, OUTLINE, 5)
    oval(660, 570, 720, 600, GREY_DARK, OUTLINE, 5)

    # Head with both cheeks bulging well past the skull outline.
    oval(566, 330, 714, 472, GREY, OUTLINE, 7)
    oval(552, 392, 632, 472, GREY_PALE, OUTLINE, 5)
    oval(648, 392, 728, 472, GREY_PALE, OUTLINE, 5)

    # Pointed ears, pink on the inside.
    shape([(584, 348), (566, 292), (622, 322)], GREY, OUTLINE, 6)
    shape([(696, 348), (714, 292), (658, 322)], GREY, OUTLINE, 6)
    shape([(588, 336), (580, 308), (606, 324)], ROSE)
    shape([(692, 336), (700, 308), (674, 324)], ROSE)

    # The burglar mask, then the expression inside it: eyes squeezed
    # shut in delight, crumbs escaping around the mouth.
    shape([(574, 366), (640, 348), (706, 366), (700, 414), (640, 430),
           (580, 414)], GREY_DARK)
    curve(592, 372, 626, 402, 15, 165, WHITE, 7)
    curve(654, 372, 688, 402, 15, 165, WHITE, 7)
    oval(624, 420, 656, 446, OUTLINE)
    curve(614, 436, 666, 472, 20, 160, OUTLINE, 6)
    for crumb_x, crumb_y in [(612, 462), (668, 458), (640, 478)]:
        oval(crumb_x - 5, crumb_y - 5, crumb_x + 5, crumb_y + 5,
             (216, 150, 84))

    # One paw is still cramming another cookie in.
    stroke([(592, 500), (612, 452)], GREY, 34)
    stroke([(592, 500), (612, 452)], OUTLINE, 3)
    cookie(616, 440, 30)
    oval(596, 428, 640, 472, GREY_DARK, OUTLINE, 5)

    # The loot sack on the floor below, overflowing; an apple rides
    # on top. The spare paw reaches down toward it.
    shape([(838, 986), (862, 856), (922, 812), (982, 856), (1006, 986)],
          (150, 116, 78), OUTLINE, 7)
    stroke([(872, 864), (972, 864)], OUTLINE, 6)
    cookie(904, 830, 28)
    cookie(952, 842, 24)
    oval(878, 788, 914, 836, CRIMSON, OUTLINE, 5)
    stroke([(896, 790), (906, 768)], (90, 60, 30), 6)
    stroke([(688, 506), (640, 540)], GREY, 32)


def guard_dog():
    """The hero of the piece, as he sees it. Big, left, beaming."""
    # Tail wagging hard enough to need motion arcs.
    curve(96, 640, 300, 900, 100, 250, FUR_DARK, 10)
    curve(64, 610, 300, 930, 100, 250, FUR_DARK, 8)
    shape([(210, 820), (96, 716), (128, 676), (248, 772)], FUR, OUTLINE, 7)
    oval(84, 664, 150, 730, FUR_PALE, OUTLINE, 6)

    # Legs and oversized feet, toe lines included.
    rounded(238, 800, 322, 962, 36, FUR, OUTLINE, 7)
    rounded(372, 800, 456, 962, 36, FUR, OUTLINE, 7)
    oval(216, 936, 344, 992, FUR_PALE, OUTLINE, 7)
    oval(352, 936, 480, 992, FUR_PALE, OUTLINE, 7)
    for toe_x in (262, 300, 398, 436):
        stroke([(toe_x, 950), (toe_x, 978)], OUTLINE, 5)

    # Round body, paler belly.
    oval(196, 520, 500, 880, FUR, OUTLINE, 8)
    oval(262, 600, 434, 856, FUR_PALE)

    # Left arm thrown wide in a thumbs-up aimed at the viewer,
    # kept clear of the ear so the gesture reads at a glance.
    stroke([(232, 620), (96, 560)], FUR, 64)
    oval(28, 470, 140, 582, FUR, OUTLINE, 7)
    rounded(88, 376, 138, 486, 24, FUR, OUTLINE, 7)
    oval(98, 386, 128, 422, FUR_PALE)
    for finger in range(3):
        curve(40 + finger * 4, 492 + finger * 26,
              132, 544 + finger * 26, 300, 80, OUTLINE, 5)

    # Right arm stretched out, paw wrapped round the torch. The
    # beam lands squarely on the jar -- and illuminates nothing
    # he has actually noticed.
    stroke([(462, 612), (584, 540)], FUR, 60)
    oval(552, 500, 632, 580, FUR, OUTLINE, 7)
    shape([(612, 512), (900, 420), (900, 620), (612, 560)],
          (255, 238, 140, 165))
    rounded(588, 500, 668, 556, 12, CRIMSON, OUTLINE, 7)
    shape([(668, 492), (706, 506), (706, 550), (668, 564)],
          (90, 90, 100), OUTLINE, 6)
    oval(694, 504, 720, 552, (255, 246, 180), OUTLINE, 5)


    # The head: enormous, dopey, radiating unearned pride.
    oval(150, 196, 546, 560, FUR, OUTLINE, 9)
    shape([(214, 250), (146, 330), (162, 520), (234, 540), (244, 360)],
          FUR_DARK, OUTLINE, 7)
    shape([(482, 250), (550, 330), (534, 520), (462, 540), (452, 360)],
          FUR_DARK, OUTLINE, 7)

    # Muzzle, glossy nose, then a grin wide enough to lose the
    # tongue out of. Two teeth, because of course.
    oval(238, 392, 458, 552, FUR_PALE, OUTLINE, 6)
    oval(302, 398, 394, 464, OUTLINE)
    oval(322, 408, 356, 432, WHITE)
    curve(246, 420, 450, 560, 15, 165, OUTLINE, 10)
    shape([(316, 516), (392, 516), (384, 606), (348, 626), (322, 600)],
          ROSE, OUTLINE, 6)
    stroke([(354, 530), (354, 600)], (214, 96, 110), 6)
    for tooth_x in (282, 404):
        rounded(tooth_x, 500, tooth_x + 30, 540, 8, WHITE, OUTLINE, 5)

    # Eyes blissfully shut, brows up, cheeks flushed.
    curve(216, 316, 300, 376, 15, 165, OUTLINE, 11)
    curve(396, 316, 480, 376, 15, 165, OUTLINE, 11)
    curve(222, 282, 294, 322, 200, 330, FUR_DARK, 9)
    curve(402, 282, 474, 322, 210, 340, FUR_DARK, 9)
    oval(196, 420, 262, 462, (244, 150, 130, 160))
    oval(434, 420, 500, 462, (244, 150, 130, 160))

    # Guard cap, brass badge with a star cut into it. No lettering
    # anywhere on the uniform.
    shape([(196, 268), (226, 150), (348, 108), (470, 150), (500, 268)],
          UNIFORM, OUTLINE, 8)
    rounded(176, 252, 520, 296, 20, UNIFORM, OUTLINE, 7)
    oval(314, 158, 382, 226, BRASS, OUTLINE, 6)
    shape([(348, 172), (356, 188), (373, 190), (360, 201), (364, 218),
           (348, 208), (332, 218), (336, 201), (323, 190), (340, 188)],
          UNIFORM)

    # Collar and its matching tag, star and all.
    curve(238, 520, 458, 640, 20, 160, CRIMSON, 26)
    oval(318, 596, 378, 656, BRASS, OUTLINE, 6)
    shape([(348, 608), (354, 622), (369, 624), (357, 633), (361, 648),
           (348, 639), (335, 648), (339, 633), (327, 624), (342, 622)],
          UNIFORM)


def heart(centre_x, centre_y, size, fill):
    """A simple six-point heart, sized by its half-width."""
    shape([(centre_x, centre_y + size),
           (centre_x - size, centre_y - size * 0.2),
           (centre_x - size * 0.55, centre_y - size),
           (centre_x, centre_y - size * 0.35),
           (centre_x + size * 0.55, centre_y - size),
           (centre_x + size, centre_y - size * 0.2)], fill, OUTLINE, 4)


def finishing_touches():
    # He adores the thief. That is the whole security problem.
    heart(566, 316, 28, ROSE)
    heart(752, 330, 22, CRIMSON)
    heart(96, 330, 20, ROSE)

    # Paw prints trail across the floorboards toward the counter,
    # evidence nobody on duty has examined.
    for print_x, print_y, _angle in [(560, 1002, 0), (668, 1002, 0),
                                     (776, 1002, 0)]:
        oval(print_x - 18, print_y - 12, print_x + 18, print_y + 16,
             (120, 76, 44))
        for toe_dx in (-20, -7, 7, 20):
            oval(print_x + toe_dx - 7, print_y - 30,
                 print_x + toe_dx + 7, print_y - 14, (120, 76, 44))


def main():
    # Painter's order: room first, then the counter and its thief,
    # then the dog in front of both, then the small storytelling
    # details on top.
    kitchen()
    countertop()
    raccoon()
    guard_dog()
    finishing_touches()

    finished = canvas.resize((SIDE, SIDE), Image.LANCZOS)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    finished.save(os.path.join(output_dir, "entry.png"), optimize=True)
    print("wrote entry.png 1024x1024")


if __name__ == "__main__":
    main()

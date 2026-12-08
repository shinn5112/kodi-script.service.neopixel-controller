"""Pure frame generation, independent of Kodi and the hardware."""
import colorsys
import math

MODES = ('off', 'solid', 'rainbow', 'breathing', 'chase')
ANIMATED = frozenset(('rainbow', 'breathing', 'chase'))
CHASE_TAIL = 6


def parse_hex(value, default=(255, 255, 255)):
    """'#RRGGBB' or 'RRGGBB' to an (r, g, b) tuple, or the default if invalid."""
    text = (value or '').strip().lstrip('#')
    if len(text) != 6:
        return default
    try:
        return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return default


def scale(color, factor):
    factor = max(0.0, min(1.0, factor))
    return tuple(int(round(channel * factor)) for channel in color)


def render(mode, count, color, t, speed):
    """Frame (list of (r, g, b)) for `count` LEDs at time `t` seconds. speed is 1-10."""
    if mode == 'solid':
        return [color] * count
    if mode == 'rainbow':
        offset = t * speed * 0.05
        return [
            tuple(int(c * 255) for c in colorsys.hsv_to_rgb((i / max(count, 1) + offset) % 1.0, 1.0, 1.0))
            for i in range(count)
        ]
    if mode == 'breathing':
        level = (1 - math.cos(t * speed * 0.6)) / 2
        return [scale(color, level)] * count
    if mode == 'chase':
        head = (t * speed * 4) % max(count, 1)
        frame = []
        for i in range(count):
            # Distance behind the head, wrapping around the strip
            behind = (head - i) % max(count, 1)
            frame.append(scale(color, 1 - behind / CHASE_TAIL) if behind < CHASE_TAIL else (0, 0, 0))
        return frame
    return [(0, 0, 0)] * count

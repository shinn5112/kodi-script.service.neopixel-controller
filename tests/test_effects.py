import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from resources.lib import effects


class EffectsTest(unittest.TestCase):
    def test_parse_hex(self):
        self.assertEqual(effects.parse_hex('#FF8800'), (255, 136, 0))
        self.assertEqual(effects.parse_hex('ff8800'), (255, 136, 0))
        self.assertEqual(effects.parse_hex('nope', (1, 2, 3)), (1, 2, 3))
        self.assertEqual(effects.parse_hex('12345', (1, 2, 3)), (1, 2, 3))

    def test_frames_have_one_colour_per_led(self):
        for mode in effects.MODES:
            frame = effects.render(mode, 7, (255, 0, 0), 1.3, 5)
            self.assertEqual(len(frame), 7, mode)
            for pixel in frame:
                self.assertTrue(all(0 <= c <= 255 for c in pixel), (mode, pixel))

    def test_off_is_dark_and_solid_is_colour(self):
        self.assertEqual(set(effects.render('off', 3, (9, 9, 9), 0, 5)), {(0, 0, 0)})
        self.assertEqual(set(effects.render('solid', 3, (9, 8, 7), 0, 5)), {(9, 8, 7)})

    def test_chase_has_one_bright_head_and_dark_rest(self):
        frame = effects.render('chase', 20, (200, 0, 0), 0, 5)
        self.assertEqual(frame[0], (200, 0, 0))
        self.assertEqual(frame[10], (0, 0, 0))

    def test_single_led_does_not_break(self):
        for mode in effects.MODES:
            self.assertEqual(len(effects.render(mode, 1, (255, 255, 255), 2.0, 10)), 1)


if __name__ == '__main__':
    unittest.main()

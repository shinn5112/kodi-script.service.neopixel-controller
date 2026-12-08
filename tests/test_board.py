import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from resources.lib import board  # noqa: E402


class BoardTests(unittest.TestCase):
    def test_detect(self):
        self.assertEqual(board.detect('Raspberry Pi 5 Model B Rev 1.0'), 'pi5')
        self.assertEqual(board.detect('Raspberry Pi 4 Model B Rev 1.4'), 'pi4')
        self.assertEqual(board.detect('Raspberry Pi 400 Rev 1.0'), 'pi4')
        self.assertEqual(board.detect('Raspberry Pi 3 Model B Plus'), 'other')
        self.assertEqual(board.detect(None), 'other')

    def test_manual_override_wins(self):
        self.assertEqual(board.resolve('pi4', 'Raspberry Pi 5 Model B'), 'pi4')
        self.assertEqual(board.resolve('auto', 'Raspberry Pi 5 Model B'), 'pi5')

    def test_pi4_core_freq_warning(self):
        self.assertTrue(board.warnings('pi4', 10, [None, 'arm_freq=1500'], 0))
        self.assertFalse(board.warnings('pi4', 10, ['core_freq=250\ncore_freq_min=250'], 0))
        self.assertFalse(board.warnings('pi5', 10, [], 0))

    def test_buffer_warning(self):
        self.assertTrue(board.warnings('pi5', 200, [], 4096))
        self.assertFalse(board.warnings('pi5', 200, [], 65536))


if __name__ == '__main__':
    unittest.main()

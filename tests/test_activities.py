import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from resources.lib import activities  # noqa: E402

VALUES = {
    'default.mode': 'solid', 'default.color': 'FF0000', 'default.brightness': 30, 'default.speed': 5,
    'idle.mode': 'breathing', 'idle.color': '00FF00', 'idle.brightness': 10, 'idle.speed': 2,
    'startup.mode': 'rainbow', 'startup.color': '0000FF', 'startup.brightness': 80, 'startup.speed': 9,
}


class ActivityTests(unittest.TestCase):
    def test_default_is_base(self):
        self.assertEqual(activities.resolve('default', VALUES)['mode'], 'solid')

    def test_inherits_unless_overridden(self):
        values = dict(VALUES, **{'idle.inherit_mode': False, 'idle.inherit_color': True,
                                 'idle.inherit_brightness': True, 'idle.inherit_speed': True})
        config = activities.resolve('idle', values)
        self.assertEqual(config, {'mode': 'breathing', 'color': 'FF0000', 'brightness': 30, 'speed': 5})

    def test_missing_inherit_flags_mean_inherit(self):
        self.assertEqual(activities.resolve('startup', VALUES), activities.resolve('default', VALUES))

    def test_current(self):
        self.assertEqual(activities.current(True, True), 'startup')
        self.assertEqual(activities.current(False, True), 'playing')
        self.assertEqual(activities.current(False, False), 'idle')

    def test_priority(self):
        self.assertEqual(activities.current(False, True, paused=True), 'paused')
        self.assertEqual(activities.current(False, False, paused=True), 'idle')
        self.assertEqual(activities.current(False, False, screensaver=True), 'screensaver')
        self.assertEqual(activities.current(True, True, screensaver=True), 'startup')
        self.assertEqual(activities.current(True, True, screensaver=True, sleeping=True), 'sleep')


if __name__ == '__main__':
    unittest.main()

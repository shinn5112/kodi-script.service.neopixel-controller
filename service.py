import json
import time

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import activities, effects
from resources.lib.strip import Strip, StripError

ADDON = xbmcaddon.Addon()
ADDON_ID = ADDON.getAddonInfo('id')
FPS = 20
RETRY_SECONDS = 30
STARTUP_TIMEOUT = 300  # seconds before startup ends even if the home window never shows


class Controller(xbmc.Monitor):
    def __init__(self):
        super().__init__()
        self.dirty = True
        self.overrides = {}
        self.forced = None
        self.startup_active = True
        self.startup_began = time.monotonic()
        self.auto = None
        self.activity = 'startup'
        self.player = xbmc.Player()

    def onSettingsChanged(self):
        # Explicit changes in the settings win over earlier runtime commands
        self.overrides = {}
        self.forced = None
        self.dirty = True

    def update_activity(self):
        """Track the activity Kodi is in. Runtime commands last until it changes."""
        if self.startup_active and (
                xbmc.getCondVisibility('Window.IsActive(home)') or time.monotonic() - self.startup_began > STARTUP_TIMEOUT):
            self.startup_active = False
        auto = activities.current(self.startup_active, self.player.isPlayingVideo())
        if auto != self.auto:
            self.auto = auto
            self.overrides = {}
            self.forced = None
            self.dirty = True
        activity = self.forced or auto
        if activity != self.activity:
            self.activity = activity
            self.dirty = True

    def onNotification(self, sender, method, data):
        if sender != ADDON_ID or method != 'Other.set':
            return
        try:
            payload = json.loads(data)
        except ValueError:
            return
        if isinstance(payload, list) and payload:
            payload = payload[0]
        if not isinstance(payload, dict):
            return
        activity = payload.get('activity')
        if activity in activities.ACTIVITIES:
            self.forced = activity
            self.startup_active = activity == 'startup'
            self.startup_began = time.monotonic()
        self.overrides.update({k: v for k, v in payload.items() if k in activities.FIELDS})
        self.dirty = True

    def read(self):
        """Current configuration: settings with runtime overrides applied."""
        addon = xbmcaddon.Addon()
        config = {
            'count': max(1, addon.getSettingInt('led_count')),
            'device': addon.getSetting('spi_device') or '/dev/spidev0.0',
            'speed_khz': addon.getSettingInt('spi_speed_khz'),
            'pixel_type': addon.getSetting('pixel_type') or 'GRB',
        }
        values = {
            'default.mode': addon.getSetting('mode') or 'off',
            'default.color': addon.getSetting('color'),
            'default.brightness': addon.getSettingInt('brightness'),
            'default.speed': addon.getSettingInt('effect_speed'),
        }
        for activity in activities.ACTIVITIES[1:]:
            values['%s.mode' % activity] = addon.getSetting(activity + '_mode') or 'off'
            values['%s.color' % activity] = addon.getSetting(activity + '_color')
            values['%s.brightness' % activity] = addon.getSettingInt(activity + '_brightness')
            values['%s.speed' % activity] = addon.getSettingInt(activity + '_speed')
            for field in activities.FIELDS:
                values['%s.inherit_%s' % (activity, field)] = addon.getSettingBool('%s_inherit_%s' % (activity, field))
        config.update(activities.resolve(self.activity, values))
        config.update(self.overrides)
        if config['mode'] not in effects.MODES:
            config['mode'] = 'off'
        config['color'] = effects.parse_hex(str(config['color']))
        config['brightness'] = max(0, min(100, int(config['brightness']))) / 100
        config['speed'] = max(1, min(10, int(config['speed'])))
        return config


def hardware_key(config):
    return (config['count'], config['device'], config['speed_khz'], config['pixel_type'])


def run():
    controller = Controller()
    strip = None
    opened_with = None
    retry_at = 0
    config = None
    static_sent = False
    start = time.monotonic()

    while not controller.abortRequested():
        controller.update_activity()
        if controller.dirty:
            controller.dirty = False
            config = controller.read()
            static_sent = False
            if strip is not None and hardware_key(config) != opened_with:
                strip.close()
                strip = None
            retry_at = 0

        if strip is None and config is not None and time.monotonic() >= retry_at:
            try:
                strip = Strip(config['device'], config['count'], config['speed_khz'], config['pixel_type'])
                opened_with = hardware_key(config)
            except StripError as error:
                xbmc.log('[%s] %s' % (ADDON_ID, error), xbmc.LOGERROR)
                xbmcgui.Dialog().notification('NeoPixel Control', str(error), xbmcgui.NOTIFICATION_ERROR)
                retry_at = time.monotonic() + RETRY_SECONDS

        if strip is None:
            controller.waitForAbort(1)
            continue

        if config['mode'] in effects.ANIMATED:
            frame = effects.render(config['mode'], config['count'], config['color'], time.monotonic() - start, config['speed'])
            strip.show(frame, config['brightness'])
            controller.waitForAbort(1 / FPS)
        else:
            if not static_sent:
                frame = effects.render(config['mode'], config['count'], config['color'], 0, config['speed'])
                strip.show(frame, config['brightness'])
                static_sent = True
            controller.waitForAbort(0.5)

    if strip is not None:
        strip.close()


if __name__ == '__main__':
    run()

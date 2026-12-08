import json
import time

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import effects
from resources.lib.strip import Strip, StripError

ADDON = xbmcaddon.Addon()
ADDON_ID = ADDON.getAddonInfo('id')
FPS = 20
RETRY_SECONDS = 30


class Controller(xbmc.Monitor):
    def __init__(self):
        super().__init__()
        self.dirty = True
        self.overrides = {}

    def onSettingsChanged(self):
        # Explicit changes in the settings win over earlier runtime commands
        self.overrides = {}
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
        if isinstance(payload, dict):
            self.overrides.update({k: v for k, v in payload.items() if k in ('mode', 'color', 'brightness', 'speed')})
            self.dirty = True

    def read(self):
        """Current configuration: settings with runtime overrides applied."""
        addon = xbmcaddon.Addon()
        config = {
            'count': max(1, addon.getSettingInt('led_count')),
            'device': addon.getSetting('spi_device') or '/dev/spidev0.0',
            'speed_khz': addon.getSettingInt('spi_speed_khz'),
            'pixel_type': addon.getSetting('pixel_type') or 'GRB',
            'mode': addon.getSetting('mode') or 'off',
            'color': addon.getSetting('color'),
            'brightness': addon.getSettingInt('brightness'),
            'speed': addon.getSettingInt('effect_speed'),
        }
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

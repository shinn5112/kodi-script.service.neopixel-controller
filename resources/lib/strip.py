import os


class StripError(Exception):
    pass


class Strip:
    """Thin wrapper around NeoPixelStrip that applies brightness and checks the SPI device first."""

    def __init__(self, device, count, speed_khz, pixel_type):
        if not os.path.exists(device):
            raise StripError('%s not found: is SPI enabled?' % device)
        if not os.access(device, os.R_OK | os.W_OK):
            raise StripError('No permission to use %s' % device)
        try:
            from neopixel_driver import NeoPixelStrip, PixelType, SpiError
        except ImportError as error:
            raise StripError('script.module.neopixel-driver is not importable: %s' % error)
        self.count = count
        try:
            self._neo = NeoPixelStrip(device, count, speed_khz, PixelType[pixel_type])
        except SpiError as error:
            raise StripError(str(error))

    def show(self, frame, brightness):
        factor = max(0.0, min(1.0, brightness))
        for index, (red, green, blue) in enumerate(frame[:self.count]):
            self._neo.set_led_color(index, int(red * factor), int(green * factor), int(blue * factor))
        self._neo.update_strip(sleep_duration=None)

    def close(self):
        try:
            self._neo.clear_strip()
            self._neo.update_strip(sleep_duration=None)
            self._neo.close()
        except Exception:
            pass

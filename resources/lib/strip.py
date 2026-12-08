import os


class StripError(Exception):
    pass


class Strip:
    """Thin wrapper around Pi5Neo that applies brightness and checks the SPI device first."""

    def __init__(self, device, count, speed_khz, pixel_type):
        if not os.path.exists(device):
            raise StripError('%s not found: is SPI enabled?' % device)
        if not os.access(device, os.R_OK | os.W_OK):
            raise StripError('No permission to use %s' % device)
        try:
            from pi5neo import EPixelType, Pi5Neo
        except ImportError as error:
            raise StripError('Pi5Neo or spidev is not importable: %s' % error)
        self.count = count
        try:
            self._neo = Pi5Neo(device, count, speed_khz, EPixelType[pixel_type], quiet_mode=True)
        except ImportError as error:
            raise StripError(str(error))
        if not self._neo.is_open:
            raise StripError('Could not open %s' % device)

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

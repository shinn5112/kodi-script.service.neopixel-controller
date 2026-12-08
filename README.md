# NeoPixel Controller (script.service.neopixel-controller)

Kodi service that drives a strip of WS2812/SK6812 NeoPixels on a **Raspberry Pi 4 or 5** over SPI, using `script.module.neopixel-driver` (rpi-ws281x is not used: as far as I know it does not support the Pi 5, and the SPI route covers both boards).

- Settings: number of LEDs, SPI device/speed, colour order, mode (off, solid, rainbow, breathing, chase), colour, brightness, effect speed.
- From skins/add-ons: `RunScript(script.service.neopixel-controller,mode=solid,color=ff8800,brightness=40)`. Keys: activity, mode, color, brightness, speed. Runtime commands last until the settings change or the activity changes.
- **Activities:** `default` is the base configuration. `startup` runs from service start until Kodi's home window shows (also callable with `activity=startup`), `playing` runs while a video plays, and `paused` runs while that video is paused, `screensaver` runs during the screensaver or when the display powers off, `sleep` runs between Kodi's suspend and wake (lights off by default), and `idle` runs otherwise (music counts as idle). Priority: sleep, startup, screensaver, paused/playing, idle. Startup, idle and playing each inherit any field you leave on "Use default ...". `default` is the base and is only entered with `activity=default`.

## Requirements

- SPI enabled (`dtparam=spi=on`), strip data on GPIO10 (MOSI), common ground, level shifter recommended.
- The user running Kodi can read/write `/dev/spidev0.0` (e.g. member of the `spi` group).
- No compiled `spidev` module is needed: the driver talks to the device through the kernel ioctl interface in pure Python.

- **Board:** the Raspberry Pi model is auto-detected from `/proc/device-tree/model` and can be overridden in the settings. Warnings go to the Kodi log.
  - Pi 4: SPI timing follows the core clock, so pin it with `core_freq=250` and `core_freq_min=250` in `config.txt` (`/flash/config.txt` on LibreELEC). The service warns if neither is set.
  - Over about 170 LEDs: set `spidev.bufsiz=65536` on the kernel command line. The service warns when the strip exceeds the SPI buffer.

Not yet tested on hardware, on either board.

## Tests

`python3 -m unittest discover tests`

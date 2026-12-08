# NeoPixel Controller (script.service.neopixel-controller)

Kodi service that drives a strip of WS2812/SK6812 NeoPixels on a **Raspberry Pi 5** over SPI, using `script.module.pi5neo` (rpi-ws281x does not support the Pi 5).

- Settings: number of LEDs, SPI device/speed, colour order, mode (off, solid, rainbow, breathing, chase), colour, brightness, effect speed.
- From skins/add-ons: `RunScript(script.service.neopixel-controller,mode=solid,color=ff8800,brightness=40)`. Keys: activity, mode, color, brightness, speed. Runtime commands last until the settings change or the activity changes.
- **Activities:** `default` is the base configuration. `startup` runs from service start until Kodi's home window shows (also callable with `activity=startup`), and `idle` runs when nothing is playing. Startup and idle each inherit any field you leave on "Use default ...". Playback currently uses `default`.

## Requirements

- SPI enabled (`dtparam=spi=on`), strip data on GPIO10 (MOSI), common ground, level shifter recommended.
- The user running Kodi can read/write `/dev/spidev0.0` (e.g. member of the `spi` group).
- Kodi's Python can `import spidev` (it is needed by Pi5Neo).

Not yet tested on hardware.

## Tests

`python3 -m unittest discover tests`

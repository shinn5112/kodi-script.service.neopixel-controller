"""Raspberry Pi model detection and per-board SPI checks, independent of Kodi."""
import re

MODEL_PATH = '/proc/device-tree/model'
CONFIG_PATHS = ('/flash/config.txt', '/boot/firmware/config.txt', '/boot/config.txt')
BUFSIZ_PATH = '/sys/module/spidev/parameters/bufsiz'
BOARDS = ('auto', 'pi5', 'pi4', 'other')
BYTES_PER_LED = 24  # SPI bytes the driver sends per RGB LED
DEFAULT_BUFSIZ = 4096


def _read(path):
    try:
        with open(path, 'r', errors='replace') as handle:
            return handle.read().replace('\x00', '').strip()
    except OSError:
        return None


def detect(model_text):
    """'pi5', 'pi4' or 'other' from the device-tree model string."""
    text = (model_text or '').lower()
    if re.search(r'raspberry pi (5|500)\b|compute module 5', text):
        return 'pi5'
    if re.search(r'raspberry pi (4|400)\b|compute module 4', text):
        return 'pi4'
    return 'other'


def resolve(setting, model_text):
    return detect(model_text) if setting in (None, '', 'auto') else setting


def core_freq_pinned(config_texts):
    """True if a config.txt fixes core_freq, which keeps the Pi 4 SPI clock stable."""
    pattern = re.compile(r'^\s*core_freq(_min)?\s*=\s*\d+', re.M)
    return any(pattern.search(text) for text in config_texts if text)


def warnings(board, led_count, config_texts, bufsiz):
    found = []
    if board == 'other':
        found.append('Unrecognised board: only Raspberry Pi 4 and 5 are supported, trying SPI anyway')
    if board == 'pi4' and not core_freq_pinned(config_texts):
        found.append('Pi 4 SPI timing follows the core clock; set core_freq=250 and core_freq_min=250 in config.txt')
    limit = bufsiz or DEFAULT_BUFSIZ
    if led_count * BYTES_PER_LED > limit:
        found.append('%d LEDs exceed the %d byte SPI buffer; set spidev.bufsiz=65536 on the kernel command line'
                     % (led_count, limit))
    return found


def check(setting, led_count):
    """Board in use and any warnings, reading the system files."""
    board = resolve(setting, _read(MODEL_PATH))
    configs = [_read(path) for path in CONFIG_PATHS]
    try:
        bufsiz = int(_read(BUFSIZ_PATH) or 0)
    except ValueError:
        bufsiz = 0
    return board, warnings(board, led_count, configs, bufsiz)

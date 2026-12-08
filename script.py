"""Control the strip from skins/add-ons.

RunScript(script.service.neopixel-controller,mode=solid,color=ff8800,brightness=40)
Also activity=default|startup|idle switches to that activity until Kodi's activity next changes.
Keys: mode (off|solid|rainbow|breathing|chase), color (hex), brightness (0-100), speed (1-10).
"""
import json
import sys

import xbmc
import xbmcaddon

ADDON_ID = 'script.service.neopixel-controller'
KEYS = ('activity', 'mode', 'color', 'brightness', 'speed')


def parse(arguments):
    payload = {}
    for argument in arguments:
        key, _, value = argument.partition('=')
        if key in KEYS and value:
            payload[key] = value
    return payload


if __name__ == '__main__':
    payload = parse(sys.argv[1:])
    if not payload:
        # Started from the add-on list without arguments
        xbmcaddon.Addon().openSettings()
    else:
        request = {
            'jsonrpc': '2.0', 'id': 1, 'method': 'JSONRPC.NotifyAll',
            'params': {'sender': ADDON_ID, 'message': 'set', 'data': payload},
        }
        xbmc.executeJSONRPC(json.dumps(request))

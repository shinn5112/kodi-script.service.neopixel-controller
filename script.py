"""Control the strip from skins/add-ons.

RunScript(service.neopixel.shinn512,mode=solid,color=ff8800,brightness=40)
Keys: mode (off|solid|rainbow|breathing|chase), color (hex), brightness (0-100), speed (1-10).
"""
import json
import sys

import xbmc

ADDON_ID = 'service.neopixel.shinn512'
KEYS = ('mode', 'color', 'brightness', 'speed')


def parse(arguments):
    payload = {}
    for argument in arguments:
        key, _, value = argument.partition('=')
        if key in KEYS and value:
            payload[key] = value
    return payload


if __name__ == '__main__':
    payload = parse(sys.argv[1:])
    if payload:
        request = {
            'jsonrpc': '2.0', 'id': 1, 'method': 'JSONRPC.NotifyAll',
            'params': {'sender': ADDON_ID, 'message': 'set', 'data': payload},
        }
        xbmc.executeJSONRPC(json.dumps(request))

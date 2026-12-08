"""Activity resolution, independent of Kodi.

An activity maps to a light configuration. 'default' is the base; the other
activities override only the fields they set.
"""
ACTIVITIES = ('default', 'startup', 'idle', 'playing', 'paused', 'screensaver', 'sleep')
FIELDS = ('mode', 'color', 'brightness', 'speed')


def resolve(activity, values):
    """Configuration for an activity.

    `values` maps '<activity>.<field>' to the configured value and
    '<activity>.inherit_<field>' to a bool (True means use the default's value).
    """
    config = {field: values['default.' + field] for field in FIELDS}
    if activity == 'default' or activity not in ACTIVITIES:
        return config
    for field in FIELDS:
        if not values.get('%s.inherit_%s' % (activity, field), True):
            config[field] = values['%s.%s' % (activity, field)]
    return config


def current(startup_active, playing_video, paused=False, screensaver=False, sleeping=False):
    """The activity Kodi is in, by priority. 'default' is only the base and never entered automatically."""
    if sleeping:
        return 'sleep'
    if startup_active:
        return 'startup'
    if screensaver:
        return 'screensaver'
    if playing_video:
        return 'paused' if paused else 'playing'
    return 'idle'

"""
conditions.py - road conditions, weather and light for a whole game (rulebook p.12 and the Targeting Modifiers Table, p.39).

Stored in games/<id>/conditions.json as {'weather', 'surface', 'light'}; set_for_game also copies them into every player snapshot
('conditions'), where handling.condition_extra reads them for each maneuver and hazard.

    weather   clear | light rain (+D1, fire -2) | heavy rain (+D2, fire -3) | fog (fire -3) | light snow (+D2) | heavy snow (+D3)
    surface   paved | off-road (+D1 to maneuvers only) | gravel (+D1) | ice (ice or packed snow, +D4)
    light     day | night (fire -3)
Rain, fog and night do not add up: the worst visibility modifier counts.
"""
import json
import os

WEATHER = {'clear': (0, 0), 'light rain': (1, -2), 'heavy rain': (2, -3), 'fog': (0, -3), 'light snow': (2, 0), 'heavy snow': (3, 0)}
SURFACE = {'paved': (0, False), 'off-road': (1, True), 'gravel': (1, False), 'ice': (4, False)}      # (D, maneuvers only)
LIGHT = {'day': 0, 'night': -3}
DEFAULT = {'weather': 'clear', 'surface': 'paved', 'light': 'day'}


def clean(cond):
    c = dict(DEFAULT)
    for k, table in (('weather', WEATHER), ('surface', SURFACE), ('light', LIGHT)):
        v = str((cond or {}).get(k, c[k])).strip().lower()
        if v in table:
            c[k] = v
    return c


def path_for(game_dir):
    return os.path.join(game_dir, 'conditions.json')


def load(game_dir):
    try:
        with open(path_for(game_dir), encoding='utf-8') as f:
            return clean(json.load(f))
    except (OSError, ValueError):
        return dict(DEFAULT)


def save(game_dir, cond):
    c = clean(cond)
    with open(path_for(game_dir), 'w', encoding='utf-8') as f:
        json.dump(c, f)
    return c


def extra_difficulty(cond, source='maneuver'):
    """(extra D, why) for a maneuver or a hazard under these conditions."""
    c = clean(cond)
    parts = []
    wd = WEATHER[c['weather']][0]
    if wd:
        parts.append((wd, c['weather']))
    sd, maneuvers_only = SURFACE[c['surface']]
    if sd and (source == 'maneuver' or not maneuvers_only):
        parts.append((sd, 'ice or packed snow' if c['surface'] == 'ice' else c['surface']))
    return sum(p for p, _ in parts), ', '.join(n for _, n in parts)


def visibility_modifier(cond):
    """(to-hit modifier, why): the worst of rain, fog and night."""
    c = clean(cond)
    options = [(WEATHER[c['weather']][1], c['weather']), (LIGHT[c['light']], c['light'])]
    worst = min(options, key=lambda o: o[0])
    return worst if worst[0] < 0 else (0, '')


def on_bad_road(cond):
    """Firing while on gravel or a bad road: -1 (Targeting Modifiers Table)."""
    return clean(cond)['surface'] in ('gravel', 'off-road')


def describe(cond):
    c = clean(cond)
    d_m, why_m = extra_difficulty(c, 'maneuver')
    d_h, _ = extra_difficulty(c, 'hazard')
    vis, _ = visibility_modifier(c)
    bits = [f"{c['weather']}, {c['surface']}, {c['light']}"]
    if d_m or d_h:
        bits.append(f"+D{d_m} to maneuvers, +D{d_h} to hazards")
    if vis:
        bits.append(f"{vis} to hit")
    return '; '.join(bits)

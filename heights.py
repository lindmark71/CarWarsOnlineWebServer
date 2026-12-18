"""
heights.py - ramps, raised platforms, pits, jumping and falling (rulebook pp.34-37).

The map's 3-D objects (the z values are inches):
    RaisedPlatform   a rectangle whose top is at local_z_ceiling_qty (a bridge deck may also have a floor above 0: cars pass under)
    Ramp             the map designer's ramp polygon (map_renderer.create_ramp): its START edge - from (local_starting_x/y_qty),
                     local_x_qty wide - is the high end (ceiling); it falls to the floor over its length (local_y_qty)
    holes            a Circle or Rect whose ceiling is at or below 0 is a pit: its bottom is at its floor
Other map objects stop a car only where their height range [floor, ceiling] overlaps the car's [z, z + its height]
(solid_records): a car can drive under a raised deck, and a car in the air can fly over a low wall or a car.

Each car's snapshot keeps 'z' (the height of its wheels) and, while it flies, 'air':
    {'z', 'v0' (its rate of climb on take-off, inches a phase), 'k' (phases in the air), 'angle' (its pitch on take-off), 'slow'}
Moving on the ground (after_move): the car follows the surface along its path. Where the surface under its centre drops away (the top
of a ramp, the edge of a platform or a pit) it leaves the ground: off a ramp it was climbing it takes off at the ramp's angle
(15, 30 or 45 degrees by the ramp's rise per inch) with the Jumping Table's rate of climb, and loses speed by the table; off anything
else it simply falls. A car with more than two wheels takes a D6 hazard for each wheel position that goes over an edge before half
of them have (and it falls).
Every phase (phase_end), whether it moved or not, a car in the air falls: its rate of climb drops by 1/4" on the first phase and every
third phase after that, and its nose drops 15 degrees at the same time (at 10 mph or less, 15 degrees at once). When it reaches a
surface it lands: a hazard of D1 per 1/4" (or part) of downward speed, D1 per 15 degrees between its pitch and the surface, HD shocks
-1; collision damage at 5 mph per 1/8" of downward speed (-10 mph landing on its wheels, -10 more with HD shocks), shared among its
wheel positions (a position with no wheels left: the underbody); more than 45 degrees off, the damage goes to its leading side.
A car in the air can only go straight ahead and cannot change speed.
Simplifications: ramp sides and pit edges are not walls; the face of a raised platform is a wall only to a car below it that is not on a
ramp; a car is always nose-first; jump jets, trailers, boats and hovercraft are not done.
"""
import math

GRID = 40.0
STEP = 0.26                      # inches a car may step up without a ramp (a kerb, rounding)
CLIFF = 0.15                     # a drop of more than this between two path samples is an edge
JUMP_TABLE = {15: 30, 30: 15, 45: 10}          # ramp angle -> mph per 1/8" of extra climb (and per 2.5 mph of speed lost)
SAMPLE_PX = 4.0


def _f(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def vehicle_height(record):
    """Rulebook p.37: cycles, trikes, subcompacts and compacts 1/4"; mid-size, sedans, luxuries, wagons 3/8"; pickups, campers, vans 1/2"."""
    import vehicle
    b = vehicle.body(record).lower()
    if vehicle.kind(record) in ('cycle', 'trike') or 'compact' in b:
        return 0.25
    if any(w in b for w in ('pickup', 'camper', 'van')):
        return 0.5
    return 0.375


# ───────────────────────────────────────── the map's surfaces ─────────────────────────────────────────
def _rect_poly(e):
    sx, sy = _f(e.get('local_starting_x_qty')) * GRID, _f(e.get('local_starting_y_qty')) * GRID
    w, h = _f(e.get('local_x_qty')) * GRID, _f(e.get('local_y_qty')) * GRID
    return [(sx, sy), (sx + w, sy), (sx + w, sy + h), (sx, sy + h)]


def _ramp(e):
    """Corners like map_renderer.create_ramp; the first edge (c1-c2) is the high end. Returns the surface dict."""
    ox, oy, ori = _f(e.get('local_x_qty')), _f(e.get('local_y_qty')), _f(e.get('orientation'))
    px, py = _f(e.get('local_starting_x_qty')) * GRID, _f(e.get('local_starting_y_qty')) * GRID
    a1, a2 = math.radians(ori + 90), math.radians(ori + 180)
    w = (round(math.sin(a1), 3), round(math.cos(a1), 3))
    ln = (round(math.sin(a2), 3), round(math.cos(a2), 3))
    c1 = (px, py)
    c2 = (px + ox * GRID * w[0], py + ox * GRID * w[1])
    c3 = (c2[0] + oy * GRID * ln[0], c2[1] + oy * GRID * ln[1])
    c4 = (c3[0] - ox * GRID * w[0], c3[1] - ox * GRID * w[1])
    floor, ceil = _f(e.get('local_z_floor_qty')), _f(e.get('local_z_ceiling_qty'), 1.0)
    rise_per_inch = (ceil - floor) / oy if oy else 1.0
    angle = 15 if rise_per_inch <= 0.375 else 30 if rise_per_inch <= 0.75 else 45
    return {'kind': 'ramp', 'poly': [c1, c2, c3, c4], 'floor': floor, 'ceiling': ceil, 'origin': c1, 'down': ln,
            'length': oy * GRID, 'angle': angle}


def _circle_poly(e):
    from collision import circle_polygon
    return circle_polygon(e)


def surfaces(records):
    """Every platform, ramp and pit on the map, as {'kind', 'poly' (px), 'floor', 'ceiling', ...}."""
    out = []
    for r in records or []:
        if not isinstance(r, dict):
            continue
        try:
            if r.get('RaisedPlatform') == 'RaisedPlatform':
                out.append({'kind': 'platform', 'poly': _rect_poly(r), 'floor': _f(r.get('local_z_floor_qty')),
                            'ceiling': _f(r.get('local_z_ceiling_qty'), 1.0)})
            elif r.get('Ramp') == 'Ramp':
                out.append(_ramp(r))
            elif (r.get('Circle') == 'Circle' or r.get('Rect') == 'Rect') and _f(r.get('local_z_ceiling_qty'), 1.0) <= 0 \
                    and _f(r.get('local_z_floor_qty')) < 0:
                poly = _circle_poly(r) if r.get('Circle') == 'Circle' else _rect_poly(r)
                out.append({'kind': 'hole', 'poly': poly, 'floor': _f(r.get('local_z_floor_qty')), 'ceiling': _f(r.get('local_z_ceiling_qty'))})
        except Exception as err:
            print(f"[HEIGHTS] skipped a map object: {err}")
    return out


def _inside(p, poly):
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-9) + x1:
            inside = not inside
    return inside


def surface_height(s, p):
    if s['kind'] == 'ramp':
        t = ((p[0] - s['origin'][0]) * s['down'][0] + (p[1] - s['origin'][1]) * s['down'][1]) / (s['length'] or 1)
        t = max(0.0, min(1.0, t))
        return s['ceiling'] - t * (s['ceiling'] - s['floor'])
    return s['ceiling'] if s['kind'] == 'platform' else s['floor']


def ground_at(p, z_ref, surfs):
    """(height, surface or None) of what a car at height z_ref would stand on at point p (px): the highest platform or ramp top
    no more than STEP above z_ref, else the ground (0, or a pit's bottom)."""
    base, under = 0.0, None
    for s in surfs:
        if s['kind'] == 'hole' and _inside(p, s['poly']):
            if s['floor'] < base:
                base, under = s['floor'], s
    best, best_s = base, under
    for s in surfs:
        if s['kind'] == 'hole' or not _inside(p, s['poly']):
            continue
        top = surface_height(s, p)
        if top <= z_ref + STEP and top > best:
            best, best_s = top, s
    return best, best_s


def starting_height(record, car, surfs):
    """A car with no height yet stands on the highest surface under its centre (starting positions are on top of platforms)."""
    if 'z' in (record or {}):
        return _f(record['z'])
    cx, cy = _f(car.get('local_starting_x_qty')) * GRID + 10.5, _f(car.get('local_starting_y_qty')) * GRID + 20.5
    return ground_at((cx, cy), 99.0, surfs)[0]


def car_z(record, car, surfs):
    air = (record or {}).get('air')
    return _f(air['z']) if air else starting_height(record, car, surfs)


# ───────────────────────────────────────── what is solid at a height ─────────────────────────────────────────
def solid_records(records, owner, z, height, surfs=None, z_of=None, on_ramp=False):
    """A copy of the phase records for collision.resolve_move with what this car cannot hit blanked out ({}; the indexes stay):
    map objects whose [floor, ceiling] does not overlap [z, z + height], pits, other cars out of its height range (z_of: {owner: (z, h)}).
    A raised platform whose top is above the car's reach is turned into a wall (unless the car is on a ramp)."""
    out = []
    lo, hi = z, z + height
    for r in records:
        if not isinstance(r, dict):
            out.append(r)
            continue
        if r.get('CarPosition') == 'CarPosition' and r.get('owner') != owner and z_of:
            oz, oh = z_of.get(r.get('owner'), (0.0, 0.375))
            out.append(r if (oz < hi and oz + oh > lo) else {})
            continue
        if r.get('RaisedPlatform') == 'RaisedPlatform':
            top, bottom = _f(r.get('local_z_ceiling_qty'), 1.0), _f(r.get('local_z_floor_qty'))
            if not on_ramp and top > z + STEP and bottom < hi:
                wall = {k: v for k, v in r.items() if k != 'RaisedPlatform'}
                wall['Rect'] = 'Rect'
                out.append(wall)
            else:
                out.append({})
            continue
        if 'local_z_floor_qty' in r and 'local_z_ceiling_qty' in r and any(r.get(t) == t for t in ('Rect', 'Circle', 'Polygon', 'Arc')):
            f, c = _f(r.get('local_z_floor_qty')), _f(r.get('local_z_ceiling_qty'), 99.0)
            if not (f < hi and c > lo):
                out.append({})
                continue
        out.append(r)
    return out


# ───────────────────────────────────────── moving ─────────────────────────────────────────
def _centers(path_quads):
    pts = [(sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4) for q in path_quads]
    dense = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / SAMPLE_PX))
        dense += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return dense + pts[-1:]


def jump_start(angle, speed):
    """(rate of climb in inches a phase, speed lost in mph) leaving a ramp of `angle` degrees at `speed` (Jumping Table, p.35)."""
    if not angle:
        return 0.0, 0
    per = JUMP_TABLE[angle]
    steps = int(abs(speed) // per)
    lost = 2.5 * steps
    return 0.25 + 0.125 * steps, int(5 * round(lost / 5.0))


def after_move(record, car_end, path_quads, heading, speed, surfs, vkind='car', reversed_trike=False):
    """A grounded car has made its move along path_quads (px outlines). Updates record['z'] / record['air'] and returns
    {'events': [captions], 'hazards': [D, ...], 'speed_lost': mph}."""
    from collision import footprint_from_center
    from dropped import wheel_points
    out = {'events': [], 'hazards': [], 'speed_lost': 0}
    if record.get('air') or not surfs:
        return out
    h = _f(record.get('z', 0.0))
    last = None
    pts = _centers(path_quads)
    fwd = (math.sin(math.radians(heading)), -math.cos(math.radians(heading)))
    for p in pts:
        g, s = ground_at(p, h, surfs)
        if g < h - CLIFF:                                         # the surface drops away under its centre: it leaves the ground
            angle = 0
            if last and last['kind'] == 'ramp':
                up = (-last['down'][0], -last['down'][1])
                if fwd[0] * up[0] + fwd[1] * up[1] > 0.5:
                    angle = last['angle']
            v0, lost = jump_start(angle, speed)
            record['air'] = {'z': h, 'v0': v0, 'k': 0, 'angle': angle, 'slow': abs(int(speed)) <= 10}
            record['z'] = h
            out['speed_lost'] = lost
            out['events'].append(f"takes off from a {angle}-degree ramp at {abs(int(speed))} mph: climbing {v0:g}\" a phase, "
                                 f"pitched {angle} degrees up" + (f", -{lost} mph" if lost else '') if angle
                                 else f"goes over the edge {h:g}\" up and starts to fall")
            return out
        h, last = g, (s if s is not None else None)
    record['z'] = round(h, 3)
    # wheels over an edge (more than two wheels: D6 each, until half are over and it falls)
    quad = footprint_from_center(_f(car_end.get('local_starting_x_qty')) * GRID + 10.5, _f(car_end.get('local_starting_y_qty')) * GRID + 20.5,
                                 _f(car_end.get('orientation')))
    wheels = wheel_points(quad, vkind, reversed_trike)
    positions = {}
    for name, pt in wheels.items():
        positions.setdefault((round(pt[0], 1), round(pt[1], 1)), name)
    off = sum(1 for pt in positions if ground_at(pt, h, surfs)[0] < h - 0.2)
    n = len(positions)
    before = int(record.get('wheels_off', 0))
    record['wheels_off'] = off
    if off * 2 > n:
        record['air'] = {'z': h, 'v0': 0.0, 'k': 0, 'angle': 0, 'slow': abs(int(speed)) <= 10}
        out['events'].append(f"has {off} of {n} wheel positions over the edge and falls")
    elif off > before and n > 2:
        for _ in range(off - before):
            out['hazards'].append(6)
        out['events'].append(f"has {off} wheel position{'s' if off > 1 else ''} over an edge: D6 hazard" + (' each' if off - before > 1 else ''))
    return out


def fall_step(record, car, surfs):
    """One phase in the air: the fall (or climb) for this phase. Returns None while it flies on, or the landing:
    {'down' (inches a phase), 'pitch', 'slope', 'ground', 'surface'}."""
    air = record.get('air')
    if not air:
        return None
    air['k'] = int(air.get('k', 0)) + 1
    k = air['k']
    v = _f(air.get('v0')) - 0.25 * math.ceil(k / 3)
    pitch = _f(air.get('angle')) - 15 * (math.ceil(k / 3) - 1) - (15 if air.get('slow') else 0)
    z_new = _f(air.get('z')) + v
    heading = _f(car.get('orientation'))
    cx, cy = _f(car.get('local_starting_x_qty')) * GRID + 10.5, _f(car.get('local_starting_y_qty')) * GRID + 20.5
    g, s = ground_at((cx, cy), max(z_new, _f(air.get('z'))), surfs)
    air['pitch'] = pitch
    if z_new > g:
        air['z'] = round(z_new, 4)
        record['z'] = air['z']
        return None
    slope = 0
    if s is not None and s['kind'] == 'ramp':
        fwd = (math.sin(math.radians(heading)), -math.cos(math.radians(heading)))
        up = (-s['down'][0], -s['down'][1])
        dot = fwd[0] * up[0] + fwd[1] * up[1]
        slope = s['angle'] if dot > 0.5 else -s['angle'] if dot < -0.5 else 0
    record.pop('air', None)
    record['z'] = round(g, 3)
    record['wheels_off'] = 0
    return {'down': max(0.0, -v), 'pitch': pitch, 'slope': slope, 'ground': g, 'surface': s['kind'] if s else 'ground'}


def landing(record, land, speed):
    """The landing hazard and collision speed (rulebook p.35). Returns {'d', 'speed', 'side', 'why'}: side 'wheels' or 'front'."""
    import vehicle
    hd = vehicle.accessory_qty(record, r'\bHD\b.*shock|heavy.?duty shock') > 0
    diff = abs(_f(land['pitch']) - _f(land['slope']))
    d = int(math.ceil(land['down'] / 0.25 - 1e-9)) + int(diff // 15) - (1 if hd else 0)
    mph = int(round(land['down'] / 0.125)) * 5
    side = 'wheels' if diff <= 45 else 'front'
    if side == 'wheels':
        mph -= 10
    if hd:
        mph -= 10
    why = (f"lands {land['down']:g}\" a phase downwards, pitched {land['pitch']:g} degrees onto a {land['slope']:g}-degree {land['surface']}"
           + (' (HD shocks)' if hd else ''))
    return {'d': max(0, d), 'speed': max(0, mph), 'side': side, 'why': why}


# ───────────────────────────────────────── every phase ─────────────────────────────────────────
def snapshot_paths(game_dir, records):
    """{owner: snapshot path} through the CarPosition player numbers (as end_of_turn does)."""
    import os
    import re
    owners = {str(r.get('player_number')): r.get('owner') for r in records if isinstance(r, dict) and r.get('CarPosition') == 'CarPosition'}
    out = {}
    for name in sorted(os.listdir(game_dir)):
        m = re.match(r'^player_(\d+)_', name)
        if m and owners.get(m.group(1)):
            out[owners[m.group(1)]] = os.path.join(game_dir, name)
    return out


def _landing_damage(record, owner, info, rng):
    """Collision damage of a landing at info['speed']: shared among the wheel positions (a position with no wheels left passes its
    share to the underbody), or all on the front when it lands more than 45 degrees off. Returns (dice event, damage reports)."""
    import vehicle
    from damage import ram_roll, apply_collision
    if info['speed'] <= 0:
        return None, []
    roll = ram_roll(info['speed'], rng)
    state = vehicle.damage_state(record)
    reports = []
    if info['side'] == 'front':
        rep = apply_collision(state, 'front', roll['damage'])
        reports.append(dict(rep, owner=owner, points=roll['damage'], why='landing nose first'))
        where = 'its front'
    else:
        corners = vehicle.corners(state)
        names = sorted(corners)
        share, odd = divmod(roll['damage'], max(1, len(names)))
        extra = set(rng.sample(names, odd)) if odd else set()
        parts, under = [], 0
        for c in names:
            pts = share + (1 if c in extra else 0)
            live = [t for t in corners[c] if t['dp'] > 0]
            if not live:
                under += pts
                continue
            each, rest = divmod(pts, len(live))
            for i, t in enumerate(live):
                t['dp'] = max(0, t['dp'] - each - (1 if i < rest else 0))
            parts.append(f"{c.replace('_', ' ')} {pts}")
        if under:
            rep = apply_collision(state, 'underbody', under)
            reports.append(dict(rep, owner=owner, points=under, why='landing on a corner with no wheels'))
            parts.append(f"underbody {under}")
        where = ', '.join(parts)
    ev = {'kind': 'landing', 'rolls': roll['rolls'], 'expression': roll['expression'], 'count': roll['count'], 'modifier': roll['modifier'],
          'total': roll['total'], 'damage': roll['damage'], 'between': [owner],
          'caption': f"{owner} lands at a collision speed of {info['speed']} mph ({roll['expression']}) = {roll['damage']} damage: {where}"}
    return ev, reports


def phase_end(game_dir, records, phase_file, rng=None):
    """After a phase's movement: every car in the air falls a phase (fall_step) and may land (landing hazard and damage).
    The dice go into `records` as ControlRecords. Returns the log lines."""
    import random
    import damage as _damage
    import handling
    from damage_io import read_snapshot, write_snapshot, record_side_events
    rng = rng or _damage.RNG or random.SystemRandom()
    surfs = surfaces(records)
    log = []
    for owner, path in snapshot_paths(game_dir, records).items():
        rec, wrapped = read_snapshot(path)
        if not rec or not rec.get('air'):
            continue
        car = next((r for r in reversed(records) if isinstance(r, dict) and r.get('CarPosition') == 'CarPosition' and r.get('owner') == owner), None)
        if car is None:
            continue
        land = fall_step(rec, car, surfs)
        if land is None:
            write_snapshot(path, rec, wrapped)
            log.append(f"{owner} is in the air at {rec['z']:g}\" (phase {rec['air']['k']})")
            continue
        speed = abs(int(float(car.get('current_speed', 0) or 0)))
        info = landing(rec, land, speed)
        before = [dict(t) for t in (rec.get('damage_state') or {}).get('tires') or []]
        ev, reports = _landing_damage(rec, owner, info, rng)
        write_snapshot(path, rec, wrapped)
        events = [{'kind': 'landing', 'rolls': [], 'between': [owner], 'caption': f"{owner} {info['why']}: a D{info['d']} hazard"}]
        if ev:
            events.append(ev)
        record_side_events(records, phase_file, events, 'landing', owner)
        log.append(f"{owner} lands: D{info['d']}, collision speed {info['speed']}")
        state_now = read_snapshot(path)[0].get('damage_state') or {}
        blown = handling.destroyed_tires(before, state_now) if before else []
        if blown:
            handling.blowout_event(path, owner, blown, speed, records, phase_file, why='landing')
        if info['d'] > 0:
            handling.handling_event(path, owner, info['d'], 'hazard', speed, 'landing', records, phase_file)
    for line in log:
        print(f"[HEIGHTS] {line}")
    return log

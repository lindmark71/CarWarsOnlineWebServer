"""
debris.py - debris and obstacle counters produced by damage. Pure rules: no file access. The counters are plain dicts that
go straight into the phase file, where map_renderer.py draws them.

Sizes (a small square is 1/4 of a car length, 10 px; a car is 1 length x 1/2 length, 4 x 2 small squares):
  debris counter    1/2 x 1/4 length (21 x 11 px, debris.bmp), its long edge lined up with the armor that was hit
  obstacle counter  1/2 x 1/2 length (21 x 21 px, obstacle.bmp), the same size as a mine counter
  map_renderer.py draws them with those images from the dropped_images table, like dropped weapons.

When they are produced (per car, per phase; the movement and combat files of one phase count together):
  debris     the car receives gunfire or collision damage of 10 to 19 points this phase
  obstacle   the car receives gunfire or collision damage of 20 points or more this phase
  Each is produced at most once per car per phase. A car that reaches 10 and later 20 in the same phase gets both;
  one that goes straight to 20 or more gets only the obstacle.

Where they go (the counter turns with the car):
  front      lined up with the front armor, directly under the front edge of the car
  back, left, right   exactly where a dropped weapon goes on that side (placement.project_destination)
  top, underbody      behind the car, as for the back
  The car's pose is the one at the moment of impact (before a struck car is pushed or pivoted), so the counters of two cars
  that hit each other land together at the point of contact.

Wreck: a car that explodes (or shatters, the optional Confetti rule) is replaced by one counter per 200 lbs, a mix of debris
and obstacles scattered around where it was.

Use:
    triggered = add_to_phase_tally(state, phase_key(phase_file), report)
    counters  = counters_for_tally(triggered, car, side, owner, phase_file, existing_ids, existing_counters=...)
    wreck     = wreck_counters(car, weight_lbs, owner, phase_file, existing_ids, existing_counters)

A counter record: {'Debris': 'Debris' | 'Obstacle': 'Obstacle', 'id', 'kind', 'local_starting_x_qty', 'local_starting_y_qty'
(its CENTER, in map units, like a dropped weapon), 'orientation' (degrees, the car's), 'width_px' (across the car),
'length_px' (along the car), 'side', 'from_car', 'created', 'movable', 'why'}.
"""
import math
import random

from placement import project_destination

GRID_PX = 40.0                  # px per map unit (one car length)
CAR_W_PX, CAR_L_PX = 21.0, 41.0
SQUARE_PX = 10.0                # a small square: 1/4 of a car length

DEBRIS_SIZE = (21.0, 11.0)      # px (width, length): 1/2 x 1/4 length - the size of debris.bmp in the dropped_images table
OBSTACLE_SIZE = (21.0, 21.0)    # px: 1/2 x 1/2 length, like a mine counter - the size of obstacle.bmp (and mines.bmp)

DEBRIS_POINTS = 10              # 10-19 points in a phase: debris
OBSTACLE_POINTS = 20            # 20 or more points in a phase: an obstacle
WRECK_LBS_PER_COUNTER = 200     # an exploded/shattered car leaves one counter per 200 lbs
CONFETTI_LBS_PER_POINT = 50     # optional Confetti rule: 1 point per 50 lbs in one phase shatters the car
CONFETTI_ENABLED = False
WRECK_SCATTER_UNITS = 1.0       # wreck counters land within this many car lengths of where the car was

_FACING = {'front': 'Front', 'back': 'Back', 'rear': 'Back', 'left': 'Left', 'right': 'Right',
           'top': 'Back', 'turret': 'Back', 'underbody': 'Back', 'under': 'Back', 'bottom': 'Back'}


# ───────────────────────────────────────── what happened this phase ─────────────────────────────────────────
def phase_key(phase_file):
    """'T1P3M.txt' / 'T1P3C' -> 'T1P3': the movement and combat files of one phase are the same phase."""
    name = str(phase_file or '').split('.')[0]
    return name[:-1] if name[-1:] in ('M', 'C') else name


def add_to_phase_tally(state, key, report):
    """Adds one damage report (damage.apply_collision / apply_gunfire) to the car's total for this phase, kept in
    state['phase_tally'] (it starts over when the phase changes). Returns what this report newly produces:
    {'debris': bool, 'obstacle': bool, 'why': [...]}."""
    tally = state.get('phase_tally')
    if not tally or tally.get('phase') != key:
        tally = {'phase': key, 'points': 0, 'debris': False, 'obstacle': False}
        state['phase_tally'] = tally
    tally['points'] += max(0, int(report.get('damage', 0)))

    out = {'debris': False, 'obstacle': False, 'why': [f"{tally['points']} points this phase"]}
    if tally['points'] >= OBSTACLE_POINTS:
        if not tally['obstacle']:
            tally['obstacle'] = out['obstacle'] = True
    elif tally['points'] >= DEBRIS_POINTS and not tally['debris']:
        tally['debris'] = out['debris'] = True
    return out


def shattered(state, weight_lbs):
    """Optional Confetti rule: the car took 1 point per 50 lbs of its weight in this phase."""
    tally = state.get('phase_tally') or {}
    return CONFETTI_ENABLED and weight_lbs > 0 and tally.get('points', 0) >= weight_lbs / CONFETTI_LBS_PER_POINT


# ───────────────────────────────────────── placing the counters ─────────────────────────────────────────
def _new_id(kind, phase_file, existing_ids):
    stem = str(phase_file or '').split('.')[0]
    n = 1
    while f'{stem}-{kind[0].upper()}{n}' in existing_ids:
        n += 1
    existing_ids.add(f'{stem}-{kind[0].upper()}{n}')
    return f'{stem}-{kind[0].upper()}{n}'


def counter_size(kind, side):
    """(width px across the car, length px along the car). A debris counter's long edge lines up with the armor that was hit:
    across the car for the front and back, along it for the left and right."""
    if kind == 'obstacle':
        return OBSTACLE_SIZE
    w, l = DEBRIS_SIZE
    return (l, w) if _FACING.get(side, 'Back') in ('Left', 'Right') else (w, l)


def counter_center(car, side, size, push_px=0.0):
    """The center (map units) of a counter of `size` (width, length px) for damage on `side` of the car, pushed push_px further
    out from the car. Front: under the front edge, lined up with the front armor. Others: placement.project_destination."""
    facing = _FACING.get(str(side).lower(), 'Back')
    heading = float(car.get('orientation', 0))
    a = math.radians(heading)
    fwd, rgt = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
    x0, y0 = float(car.get('local_starting_x_qty', 0)), float(car.get('local_starting_y_qty', 0))
    if facing == 'Front':
        cx = x0 + (CAR_W_PX / 2) / GRID_PX
        cy = y0 + (CAR_L_PX / 2) / GRID_PX
        ahead = (CAR_L_PX / 2 - size[1] / 2) / GRID_PX          # its front edge on the car's front edge
        x, y, out = cx + ahead * fwd[0], cy + ahead * fwd[1], fwd
    else:
        x, y = project_destination(facing=facing, orientation=heading, x0=x0, y0=y0, x_size=size[0], y_size=size[1])
        out = {'Back': (-fwd[0], -fwd[1]), 'Left': (-rgt[0], -rgt[1]), 'Right': rgt}[facing]
    return x + out[0] * push_px / GRID_PX, y + out[1] * push_px / GRID_PX


def _corners(rec):
    """The counter's four corners in px."""
    a = math.radians(float(rec.get('orientation', 0)))
    fwd, rgt = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
    cx, cy = rec['local_starting_x_qty'] * GRID_PX, rec['local_starting_y_qty'] * GRID_PX
    hw, hl = rec['width_px'] / 2, rec['length_px'] / 2
    return [(cx + sl * hl * fwd[0] + sw * hw * rgt[0], cy + sl * hl * fwd[1] + sw * hw * rgt[1])
            for sl, sw in ((1, -1), (1, 1), (-1, 1), (-1, -1))]


def _overlaps(a, b):
    """Two counters overlap (separating-axis test on their rotated rectangles; touching edges do not count)."""
    pa, pb = _corners(a), _corners(b)
    for poly in (pa, pb):
        for i in range(4):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % 4]
            nx, ny = y1 - y2, x2 - x1
            ra = [nx * x + ny * y for x, y in pa]
            rb = [nx * x + ny * y for x, y in pb]
            if max(ra) <= min(rb) + 1e-6 or max(rb) <= min(ra) + 1e-6:
                return False
    return True


def make_counter(kind, x, y, orientation, size, side=None, owner=None, phase_file=None, existing_ids=None, why=''):
    """A debris or obstacle record centered at (x, y) map units, turned to `orientation`."""
    existing_ids = existing_ids if existing_ids is not None else set()
    tag = 'Debris' if kind == 'debris' else 'Obstacle'
    rec = {tag: tag, 'id': _new_id(kind, phase_file, existing_ids), 'kind': kind,
           'local_starting_x_qty': round(x, 4), 'local_starting_y_qty': round(y, 4), 'orientation': float(orientation) % 360,
           'width_px': size[0], 'length_px': size[1], 'side': side,
           'from_car': owner, 'created': str(phase_file or '').split('.')[0], 'movable': True}
    if why:
        rec['why'] = why
    return rec


def counters_for_tally(triggered, car, side, owner, phase_file, existing_ids, existing_counters=()):
    """The counters one damage report produces (see add_to_phase_tally), placed for the side that was hit, around `car` - the
    car's pose at the moment of impact. Counters may land on top of each other: two cars hit at the same spot leave their
    counters there together. (existing_counters is accepted for older callers and not used.)"""
    out = []
    why = ', '.join(triggered.get('why') or [])
    for kind in ('debris', 'obstacle'):
        if not triggered.get(kind):
            continue
        size = counter_size(kind, side)
        x, y = counter_center(car, side, size)
        out.append(make_counter(kind, x, y, car.get('orientation', 0), size, side, owner, phase_file, existing_ids, why))
    return out


def wreck_counters(car, weight_lbs, owner, phase_file, existing_ids, existing_counters=(), rng=None, why='explosion'):
    """An exploded (or shattered) car: one counter per 200 lbs (at least one), a random mix of debris and obstacles, dropped
    around where the car was, lined up with the map. A counter that lands on another is dropped again (up to 20 tries)."""
    rng = rng or random
    cx = float(car.get('local_starting_x_qty', 0)) + (CAR_W_PX / 2) / GRID_PX
    cy = float(car.get('local_starting_y_qty', 0)) + (CAR_L_PX / 2) / GRID_PX
    count = max(1, int(round(float(weight_lbs or 0) / WRECK_LBS_PER_COUNTER)))
    placed, out = list(existing_counters), []
    for _ in range(count):
        kind = rng.choice(('debris', 'obstacle'))
        size = OBSTACLE_SIZE if kind == 'obstacle' else DEBRIS_SIZE
        for _try in range(20):
            ang, dist = rng.uniform(0, 2 * math.pi), WRECK_SCATTER_UNITS * math.sqrt(rng.random())
            rec = make_counter(kind, cx + dist * math.cos(ang), cy + dist * math.sin(ang), rng.choice((0, 90)), size,
                               None, owner, phase_file, set(existing_ids), why)
            if not any(_overlaps(rec, p) for p in placed):
                break
        existing_ids.add(rec['id'])
        placed.append(rec)
        out.append(rec)
    return out


def counters_in(records):
    """The debris and obstacle records already in a phase file."""
    return [r for r in records if r.get('Debris') == 'Debris' or r.get('Obstacle') == 'Obstacle']

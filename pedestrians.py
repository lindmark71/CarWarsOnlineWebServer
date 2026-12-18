"""
pedestrians.py - crew members on foot (Compendium pp.59-62, with the Pedestrians lines of the Targeting and Hazard tables).

A crew member who gets out of (or jumps from) a vehicle becomes a Pedestrian record in the phase files:

    {'Pedestrian': 'Pedestrian', 'id': 'PED-<owner>-<crew id>', 'owner', 'crew_id' ('crew-1'), 'title', 'x', 'y' (the center of
     his 1/4" square, in inches), 'color', 'prone', 'fallen', 'act_turn', 'stepped' ('T1P3'), 'moved_turn', 'fired_turn',
     'weapon' (a HAND_WEAPONS code), 'shots', 'oil_run', 'door' ({'turn'} while opening a door to get back in), 'condition'}

His health stays in his vehicle's snapshot: the crew entry of the damage state, marked 'outside': <pedestrian id>, so the car's own
damage no longer reaches him and he cannot work its weapons (vehicle.can_act).

What is played:
  * Movement: 1/4" (one square, diagonals too) once each phase - 12.5 mph. Not after firing in the same turn. Prone: crawling, in
    phases 1 and 3 only. Not into walls or cars. Spikes (2d: 2-3 = 1d-4 damage), oil (2d: 5+, then 7+, 9+, 11+ for each further
    oily square, or he falls; standing up again takes a second and a 7+), flaming oil (1 point at the end of each turn in it).
  * Getting out: the vehicle stopped; he stands beside his door and may act from the next turn. Jumping out of a moving vehicle:
    damage as if hit by a vehicle at (speed - 10) mph with DM 1; he lands beside it and may act from the next turn.
  * Getting back in: beside his own stopped vehicle, one turn opening the door, then in on a later turn.
  * Fire: one hand weapon (HAND_WEAPONS), once a turn, 360-degree arc, maximum range 20" (a PFT 5"); his Handgunner skill; +1 when he
    has not moved this turn. Damage to vehicles: full, half or none, as the hand weapon list's notes a and f say.
  * Being fired at: -3 (prone -1 more); armor first (body armor against gunfire, impact armor against both), then his 3 DP; a hit
    always does at least 1 point. 1 wounds, 2 knocks unconscious, 3 kills.
  * Run over (a car's move crosses his square): the collision dice at the car's speed, full to him, 1/5 (DM 1/5) to the car; a D3
    hazard for the car.

Left out: grenades and the special hand weapons (gyrosluggers, under-rifle launchers, shotgun 'both barrels'), sprinting and the
Running skill, hand-to-hand combat, boarding or climbing onto moving vehicles, burst effects on pedestrians, firing hand weapons from
inside a vehicle, stairs and buildings.
"""
import math
import random
import re

from collision import GRID, HALF_W, HALF_H, footprint_from_center, polygons_overlap, find_wall_collisions

SQUARE = 0.25                     # inches
SQUARE_PX = SQUARE * GRID
BASE_DP = 3
MAX_RANGE = 20.0
DIRS = {'N': (0, -1), 'NE': (1, -1), 'E': (1, 0), 'SE': (1, 1), 'S': (0, 1), 'SW': (-1, 1), 'W': (-1, 0), 'NW': (-1, -1)}
CRAWL_PHASES = (1, 3)
OIL_ROLLS = (5, 7, 9, 11)
STAND_ROLL = 7
TARGET_MOD = -3
PRONE_MOD = -1
RUN_OVER_HAZARD = 3
PED_DM = 0.2                      # a pedestrian's damage modifier (1/5)
JUMP_SPEED_LOSS = 10

# code: (name, GEs, damage, to-hit, shots, damage to vehicles: 'full' / 'half' / 'none', range)   (Compendium p.64)
HAND_WEAPONS = {
    'LP':    ('Light Pistol', 1, '1 hit', 8, 8, 'none', MAX_RANGE),
    'HP':    ('Heavy Pistol', 1, '2 hits', 7, 8, 'none', MAX_RANGE),
    'MP':    ('Machine Pistol', 1, '1d-2', 7, 6, 'half', MAX_RANGE),
    'GP':    ('Gauss Pistol', 1, '1d-2', 6, 20, 'none', MAX_RANGE),
    'SMG':   ('Submachine Gun', 2, '1d', 6, 10, 'half', MAX_RANGE),
    'StG':   ('Shotgun', 2, '2 hits', 6, 10, 'none', MAX_RANGE),
    'DStG':  ('Double-Barreled Shotgun', 3, '2 hits', 6, 10, 'none', MAX_RANGE),
    'R':     ('Rifle', 2, '3 hits', 7, 20, 'none', MAX_RANGE),
    'AR':    ('Assault Rifle', 3, '1d+1', 7, 10, 'half', MAX_RANGE),
    'AVR':   ('Anti-Vehicular Rifle', 3, '1d', 8, 10, 'full', MAX_RANGE),
    'HAVR':  ('Heavy AV Rifle', 4, '1d+3', 8, 10, 'full', MAX_RANGE),
    'LR':    ('Laser Rifle', 2, '1d', 6, 2, 'full', MAX_RANGE),
    'GR':    ('Gauss Rifle', 2, '1d', 6, 20, 'half', MAX_RANGE),
    'VLAW':  ('Very Light Anti-Tank Weapon', 1, '1d', 8, 1, 'full', MAX_RANGE),
    'LAW':   ('Light Anti-Tank Weapon', 2, '2d', 8, 1, 'full', MAX_RANGE),
    'LVLAW': ('Laser VLAW', 2, '2d', 6, 1, 'full', MAX_RANGE),
    'LLAW':  ('Laser LAW', 3, '3d', 6, 1, 'full', MAX_RANGE),
    'PMML':  ('Portable Micromissile Launcher', 5, '1d', 8, 8, 'full', MAX_RANGE),
    'MPRL':  ('Portable Rocket Launcher', 6, '2d', 9, 4, 'full', MAX_RANGE),
    'BAZ':   ('Bazooka', 4, '3d', 8, 1, 'full', MAX_RANGE),
    'PFT':   ('Portable Flamethrower', 5, '1d', 6, 5, 'full', 5.0),
}
DEFAULT_WEAPON = 'HP'


def weapon(code):
    w = HAND_WEAPONS.get(str(code or ''))
    if not w:
        return None
    name, ge, dmg, to_hit, shots, vs_vehicle, rng = w
    return {'code': code, 'name': name, 'ge': ge, 'damage': dmg, 'to_hit': to_hit, 'shots': shots, 'vs_vehicle': vs_vehicle, 'range': rng}


def weapon_list():
    return [weapon(c) for c in HAND_WEAPONS]


def design_hand_weapons(design):
    """Hand weapons the design lists among its personal equipment (self.pe_selection_N), as codes; [] if it lists none."""
    out = []
    for k in range(30):
        name = str(design.get(f'self.pe_selection_{k}') or '').strip().lower()
        if not name:
            continue
        for code, w in HAND_WEAPONS.items():
            if w[0].lower() == name or code.lower() == name:
                out.extend([code] * max(1, int(float(design.get(f'self.pe_qty_{k}') or 1))))
    return out


# ───────────────────────────────────────── records ─────────────────────────────────────────
def ped_id(owner, crew_sid):
    return f"PED-{owner}-{crew_sid}"


def is_ped_id(target):
    return str(target or '').startswith('PED-')


def all_peds(records):
    """The newest record of each pedestrian (a phase file holds one per pedestrian)."""
    out = {}
    for r in records:
        if isinstance(r, dict) and r.get('Pedestrian') == 'Pedestrian':
            out[r['id']] = r
    return list(out.values())


def find(records, pid):
    return next((p for p in reversed(records) if isinstance(p, dict) and p.get('Pedestrian') == 'Pedestrian' and p.get('id') == pid), None)


def center_px(ped):
    return float(ped['x']) * GRID, float(ped['y']) * GRID


def square_quad(x_in, y_in, shrink=0.5):
    cx, cy, h = x_in * GRID, y_in * GRID, SQUARE_PX / 2 - shrink
    return [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]


def snap(v):
    """The center of the 1/4" grid square that holds v (inches)."""
    return (math.floor(v / SQUARE) + 0.5) * SQUARE


def as_car(ped, moving=False):
    """A stand-in CarPosition for the targeting code (combat_modifiers works from a car's top-left and its speed)."""
    return {'CarPosition': 'CarPosition', 'owner': ped['id'], 'local_starting_x_qty': float(ped['x']) - HALF_W / GRID,
            'local_starting_y_qty': float(ped['y']) - HALF_H / GRID, 'orientation': 0, 'current_speed': 12.5 if moving else 0}


def crew_member(snapshot, crew_sid):
    state = (snapshot or {}).get('damage_state') or {}
    return next((c for c in state.get('crew') or [] if c.get('id') == crew_sid), None)


def condition(member):
    dp = int((member or {}).get('dp', BASE_DP))
    mx = int((member or {}).get('max', BASE_DP))
    if dp <= 0:
        return 'dead'
    if dp <= mx - 2:
        return 'unconscious'
    if dp < mx:
        return 'wounded'
    return 'ok'


def able(member):
    return condition(member) in ('ok', 'wounded')


def turn_phase(phase_file):
    m = re.match(r'^T(\d+)P(\d+)', str(phase_file or ''))
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def moved_this_turn(ped, turn):
    return int(ped.get('moved_turn') or -1) == turn


# ───────────────────────────────────────── where he can stand ─────────────────────────────────────────
def car_quads(records, exclude_owner=None):
    newest = {}
    for r in records:
        if isinstance(r, dict) and r.get('CarPosition') == 'CarPosition' and r.get('owner') != exclude_owner:
            newest[r['owner']] = r
    return {o: footprint_from_center(float(c['local_starting_x_qty']) * GRID + HALF_W, float(c['local_starting_y_qty']) * GRID + HALF_H,
                                     float(c.get('orientation', 0) or 0)) for o, c in newest.items()}


def _walls(records):
    """Walls a person cannot walk through: map walls that reach the ground (an overhead rail or deck is walked under)."""
    out = []
    for r in records:
        if not isinstance(r, dict) or not any(r.get(t) == t for t in ('Rect', 'Circle', 'Polygon', 'Arc')):
            continue
        try:
            if float(r.get('local_z_floor_qty', 0) or 0) > 0.1:
                continue
        except (TypeError, ValueError):
            pass
        out.append(r)
    keep = [r for r in records if isinstance(r, dict) and 'map_size' in r]
    return keep + out


def blocked(records, x_in, y_in, ignore_owner=None):
    """Why a pedestrian cannot stand in the square centered at (x_in, y_in), or None."""
    quad = square_quad(x_in, y_in)
    hits = find_wall_collisions(quad, _walls(records))
    if any(h['type'] == 'MapEdge' for h in hits):
        return 'the edge of the map'
    if hits:
        return 'a wall'
    for o, q in car_quads(records).items():
        if o != ignore_owner and polygons_overlap(quad, q):
            return f"{o}'s vehicle"
    return None


def beside_car(car, side, records):
    """A free square beside a car (its 'left' or 'right' door, else either side, else behind), or None."""
    cx, cy = float(car['local_starting_x_qty']) * GRID + HALF_W, float(car['local_starting_y_qty']) * GRID + HALF_H
    a = math.radians(float(car.get('orientation', 0) or 0))
    fx, fy, rx, ry = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
    car_q = footprint_from_center(cx, cy, math.degrees(a))
    tries = []
    for s in ([side] + [x for x in ('left', 'right') if x != side]):
        sgn = 1 if s == 'right' else -1
        for along in (0.0, 10.0, -10.0, 20.0, -20.0):
            tries.append((cx + sgn * (HALF_W + SQUARE_PX / 2 + 1) * rx + along * fx, cy + sgn * (HALF_W + SQUARE_PX / 2 + 1) * ry + along * fy))
    tries.append((cx - (HALF_H + SQUARE_PX / 2 + 1) * fx, cy - (HALF_H + SQUARE_PX / 2 + 1) * fy))
    for px, py in tries:
        for extra in (0, 1):
            x_in, y_in = snap(px / GRID), snap(py / GRID)
            if extra:                                         # the snapped square still touches the car: one more square out
                x_in, y_in = snap((px + (px - cx) / max(1e-6, math.hypot(px - cx, py - cy)) * SQUARE_PX) / GRID), \
                             snap((py + (py - cy) / max(1e-6, math.hypot(px - cx, py - cy)) * SQUARE_PX) / GRID)
            if polygons_overlap(square_quad(x_in, y_in), car_q):
                continue
            if not blocked(records, x_in, y_in):
                return x_in, y_in
    return None


def adjacent_to_car(ped, car):
    """Whether the pedestrian's square touches the car or the square next to it (within 1/4")."""
    q = footprint_from_center(float(car['local_starting_x_qty']) * GRID + HALF_W, float(car['local_starting_y_qty']) * GRID + HALF_H,
                              float(car.get('orientation', 0) or 0))
    grown = square_quad(float(ped['x']), float(ped['y']), shrink=-(SQUARE_PX + 1))
    return polygons_overlap(grown, q)


# ───────────────────────────────────────── health ─────────────────────────────────────────
def damage(member, points, source='gunfire', min_one=True):
    """Damage to a pedestrian: armor first (body armor stops gunfire; impact armor stops both), then DP. A weapon hit always does
    at least 1 point (min_one). Returns (points taken by armor, points taken by him)."""
    pts = int(points or 0)
    if pts <= 0 and not min_one:
        return 0, 0
    pts = max(1, pts) if min_one else pts
    armor = 0
    for field in (('body_armor', 'impact_armor') if source == 'gunfire' else ('impact_armor',)):
        if member.get(field, 0) > 0 and pts > 0:
            a = min(int(member[field]), pts)
            member[field] -= a
            pts -= a
            armor += a
    taken = min(int(member.get('dp', BASE_DP)), pts) if pts > 0 else 0
    member['dp'] = int(member.get('dp', BASE_DP)) - taken
    return armor, taken


def refresh(ped, member):
    ped['condition'] = condition(member)
    if ped['condition'] in ('unconscious', 'dead'):
        ped['prone'] = True


def describe_damage(name, armor, taken, member):
    bits = []
    if armor:
        bits.append(f"armor stops {armor}")
    bits.append(f"{taken} to him" if taken else 'no wound')
    return f"{name}: {', '.join(bits)} - {condition(member).upper()}"


# ───────────────────────────────────────── actions ─────────────────────────────────────────
def get_out(records, snapshot, owner, crew_sid, title, car, phase_file, weapon_code, rng=None):
    """A crew member leaves his vehicle. At 0 mph he steps out beside his door; moving, he jumps (damage as if hit at speed - 10 by
    DM 1). Returns (pedestrian record, [dice events], error)."""
    rng = rng or random.SystemRandom()
    turn, phase = turn_phase(phase_file)
    member = crew_member(snapshot, crew_sid)
    if member is None:
        return None, [], 'No such crew member.'
    if member.get('outside'):
        return None, [], f"{title} is already outside."
    if not able(member):
        return None, [], f"{title} is {condition(member)}."
    if weapon(weapon_code) is None:
        return None, [], 'Choose a hand weapon from the list.'
    side = 'right' if 'driver' not in str(title).lower() else 'left'
    spot = beside_car(car, side, records)
    if spot is None:
        return None, [], 'There is no room beside the vehicle to get out.'
    speed = abs(int(float(car.get('current_speed', 0) or 0)))
    events = []
    pid = ped_id(owner, crew_sid)
    ped = {'Pedestrian': 'Pedestrian', 'id': pid, 'owner': owner, 'crew_id': crew_sid, 'title': str(title),
           'x': spot[0], 'y': spot[1], 'color': car.get('color', 'white'), 'prone': False, 'fallen': False,
           'act_turn': turn + 1, 'stepped': '', 'moved_turn': turn, 'fired_turn': -1, 'weapon': weapon_code,
           'shots': weapon(weapon_code)['shots'], 'oil_run': 0, 'condition': 'ok', 'created': f"T{turn}P{phase}"}
    if speed > 0:
        from damage import ram_roll
        net = max(0, speed - JUMP_SPEED_LOSS)
        roll = ram_roll(net, rng) if net > 0 else {'rolls': [], 'damage': 0, 'expression': '-', 'total': 0, 'modifier': 0}
        armor, taken = damage(member, roll['damage'], 'collision', min_one=False)
        ped['prone'] = True
        events.append({'kind': 'jump', 'rolls': roll['rolls'], 'between': [owner], 'damage': roll['damage'],
                       'caption': f"{owner}'s {title} jumps from the vehicle at {speed} mph: hit as if at {net} mph, "
                                  f"{roll['expression']} = {roll['damage']} - " + describe_damage(title, armor, taken, member)})
    else:
        events.append({'kind': 'get-out', 'rolls': [], 'between': [owner],
                       'caption': f"{owner}'s {title} gets out of the vehicle with a {weapon(weapon_code)['name']} (may act next turn)"})
    member['outside'] = pid
    refresh(ped, member)
    records.append(ped)
    return ped, events, None


def step(records, ped, member, direction, phase_file, rng=None):
    """One square. Returns ([dice events], error)."""
    rng = rng or random.SystemRandom()
    turn, phase = turn_phase(phase_file)
    key = f"T{turn}P{phase}"
    d = DIRS.get(str(direction or '').upper())
    if d is None:
        return [], 'Pick a direction.'
    if not able(member):
        return [], f"{ped['title']} is {condition(member)}."
    if int(ped.get('act_turn') or 0) > turn:
        return [], f"{ped['title']} cannot act until turn {ped['act_turn']}."
    if int(ped.get('fired_turn') or -1) == turn:
        return [], 'He has fired this turn: no more moving until next turn.'
    if ped.get('stepped') == key:
        return [], 'He has already moved this phase (1/4" a phase).'
    if ped.get('prone') and phase not in CRAWL_PHASES:          # prone, or fallen on oil: he may crawl
        return [], 'Crawling: he moves only in phases 1 and 3.'
    nx, ny = float(ped['x']) + d[0] * SQUARE, float(ped['y']) + d[1] * SQUARE
    why = blocked(records, nx, ny)
    if why:
        return [], f"Blocked by {why}."
    ped['x'], ped['y'] = nx, ny
    ped.pop('door', None)                                     # walking away from an open door
    ped['stepped'] = key
    ped['moved_turn'] = turn
    return square_effects(records, ped, member, key, rng), None


def _counters_here(records, ped, key):
    import dropped
    pt = center_px(ped)
    out = []
    for c in dropped.counters_in(records):
        if dropped.is_live(c, key) and dropped._point_in(pt, dropped.counter_quad(c)):
            out.append(c)
    return out


def square_effects(records, ped, member, key, rng):
    """Spikes and oil in the square he has just entered."""
    events, oily = [], False
    name = f"{ped['owner']}'s {ped['title']}"
    for c in _counters_here(records, ped, key):
        kind = c.get('kind')
        if kind == 'spikes':
            r = [rng.randint(1, 6), rng.randint(1, 6)]
            if sum(r) <= 3:
                d = rng.randint(1, 6)
                armor, taken = damage(member, max(0, d - 4), 'gunfire', min_one=False)
                events.append({'kind': 'spikes', 'rolls': r + [d], 'between': [ped['owner']],
                               'caption': f"{name} treads on spikes: rolled {sum(r)} (2-3 hurts), 1d-4 = {max(0, d - 4)} - "
                                          + describe_damage(ped['title'], armor, taken, member)})
            else:
                events.append({'kind': 'spikes', 'rolls': r, 'between': [ped['owner']],
                               'caption': f"{name} crosses spikes: rolled {sum(r)}, unhurt"})
        elif kind in ('oil', 'pyrophoric_oil', 'flaming_oil'):
            oily = True
            need = OIL_ROLLS[min(len(OIL_ROLLS) - 1, int(ped.get('oil_run') or 0))]
            r = [rng.randint(1, 6), rng.randint(1, 6)]
            ok = sum(r) >= need
            if not ok:
                ped['fallen'] = True
                ped['prone'] = True
            events.append({'kind': 'oil', 'rolls': r, 'between': [ped['owner']],
                           'caption': f"{name} on {'burning ' if kind == 'flaming_oil' else ''}oil: needs {need}+, rolled {sum(r)} - "
                                      + ('keeps his feet' if ok else 'FALLS (stand up: a second and a 7+, or crawl)')})
    ped['oil_run'] = (int(ped.get('oil_run') or 0) + 1) if oily else 0
    refresh(ped, member)
    return events


def go_prone(ped, member, phase_file):
    if ped.get('prone'):
        return [], 'He is already down.'
    ped['prone'] = True
    return [{'kind': 'prone', 'rolls': [], 'between': [ped['owner']], 'caption': f"{ped['owner']}'s {ped['title']} drops prone"}], None


def stand_up(ped, member, phase_file, rng=None):
    """A full second: he can do nothing else this turn. After a fall on oil it takes a 7 or better."""
    rng = rng or random.SystemRandom()
    turn, _ = turn_phase(phase_file)
    if not able(member):
        return [], f"{ped['title']} is {condition(member)}."
    if not ped.get('prone'):
        return [], 'He is already standing.'
    if moved_this_turn(ped, turn) or int(ped.get('fired_turn') or -1) == turn or int(ped.get('act_turn') or 0) > turn:
        return [], 'Standing up takes a whole turn: he has already acted this turn.'
    ped['act_turn'] = turn + 1
    ped['moved_turn'] = turn
    if ped.get('fallen'):
        r = [rng.randint(1, 6), rng.randint(1, 6)]
        ok = sum(r) >= STAND_ROLL
        if ok:
            ped['fallen'] = ped['prone'] = False
        return [{'kind': 'stand', 'rolls': r, 'between': [ped['owner']],
                 'caption': f"{ped['owner']}'s {ped['title']} tries to stand on the oil: needs {STAND_ROLL}+, rolled {sum(r)} - "
                            + ('up (next turn)' if ok else 'still down')}], None
    ped['prone'] = False
    return [{'kind': 'stand', 'rolls': [], 'between': [ped['owner']],
             'caption': f"{ped['owner']}'s {ped['title']} stands up (may act next turn)"}], None


def get_in(records, ped, member, car, phase_file):
    """Beside his own stopped vehicle: one turn opening the door, then in. Returns ([events], done, error)."""
    turn, _ = turn_phase(phase_file)
    if not able(member):
        return [], False, f"{ped['title']} is {condition(member)}."
    if car is None:
        return [], False, 'His vehicle is gone.'
    if abs(float(car.get('current_speed', 0) or 0)) > 0:
        return [], False, 'The vehicle must be stopped (climbing onto a moving vehicle is not played).'
    if ped.get('prone'):
        return [], False, 'Stand up first.'
    if not adjacent_to_car(ped, car):
        return [], False, 'He must be standing beside the vehicle.'
    door = ped.get('door') or {}
    if not door:
        ped['door'] = {'turn': turn}
        ped['moved_turn'] = turn
        return [{'kind': 'door', 'rolls': [], 'between': [ped['owner']],
                 'caption': f"{ped['owner']}'s {ped['title']} opens the door (gets in next turn)"}], False, None
    if int(door.get('turn', turn)) >= turn:
        return [], False, 'Opening the door takes this turn: he gets in next turn.'
    member.pop('outside', None)
    records[:] = [r for r in records if not (isinstance(r, dict) and r.get('Pedestrian') == 'Pedestrian' and r.get('id') == ped['id'])]
    return [{'kind': 'get-in', 'rolls': [], 'between': [ped['owner']],
             'caption': f"{ped['owner']}'s {ped['title']} gets back into the vehicle"}], True, None


# ───────────────────────────────────────── shooting ─────────────────────────────────────────
def target_modifiers(ped):
    out = [('pedestrian target', TARGET_MOD)]
    if ped.get('prone'):
        out.append(('prone pedestrian', PRONE_MOD))
    return out


def roll_damage(w, rng):
    """(damage, rolls, natural sixes, text) for a hand weapon's damage ('2 hits', '1d-2', '3d')."""
    m = re.match(r'^\s*(\d+)(?:/\d+)?\s*hits?', w['damage'])
    if m:
        return int(m.group(1)), [], 0, w['damage']
    from gunfire import roll_gunfire_damage
    r = roll_gunfire_damage(w['damage'], rng)
    return r['damage'], r['rolls'], r['natural_sixes'], f"{r['expression']} = {r['damage']}"


def vehicle_points(w, points):
    """What a hand weapon does to a vehicle: full, half (rounded down) or nothing (notes a and f)."""
    if w['vs_vehicle'] == 'full':
        return points
    if w['vs_vehicle'] == 'half':
        return points // 2
    return 0


def run_over(records, owner, path_quads, start_quad, phase_key):
    """The pedestrians a car's move ran over: their square overlaps the path, they were not under the car at the start, and this car
    has not hit them yet this phase. Marks each as hit."""
    out = []
    for ped in all_peds(records):
        if ped.get('condition') == 'dead':
            continue
        q = square_quad(float(ped['x']), float(ped['y']))
        if start_quad and polygons_overlap(q, start_quad):
            continue
        if (ped.get('run_over') or {}).get(owner) == phase_key:
            continue
        if any(polygons_overlap(q, pq) for pq in path_quads):
            ped.setdefault('run_over', {})[owner] = phase_key
            out.append(ped)
    return out


def end_of_turn(records, member_of, turn, rng=None):
    """Flaming oil: 1 point to each pedestrian standing in it (body armor protects). member_of(ped) -> (crew entry, save) or None.
    Returns [dice events]."""
    rng = rng or random.SystemRandom()
    events = []
    key = f"T{turn}P5"
    for ped in all_peds(records):
        if ped.get('condition') == 'dead':
            continue
        if any(c.get('kind') == 'flaming_oil' for c in _counters_here(records, ped, key)):
            got = member_of(ped)
            if not got:
                continue
            member, save = got
            armor, taken = damage(member, 1, 'gunfire', min_one=False)
            refresh(ped, member)
            save()
            events.append({'kind': 'flaming-oil', 'rolls': [], 'between': [ped['owner']],
                           'caption': f"{ped['owner']}'s {ped['title']} burns in flaming oil: 1 point - "
                                      + describe_damage(ped['title'], armor, taken, member)})
    return events

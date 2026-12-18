"""
dropped.py - what dropped weapons do once they are on the map (rulebook pp.44-45, 99-101).

A dropped weapon is a 'DroppedWeaponAsset' record in the phase file: its CENTER (local_starting_x/y_qty, map units), its orientation
(the car's), 'name' (the image: mines.bmp, oil.bmp ...), and - for counters dropped since this module - 'id', 'kind', 'created'
('T1P3'), 'width_px' and 'length_px'. Older records without them get the kind from the image name and the image's size.

  mines        a wheel over the counter sets them off on 1-4 (a wheel only in an adjacent square, 1-2): 2d to the underbody (Spear 1000:
               2d+3) and 1d to each tire within 1" of the counter (Spear: 1d-3); it is enemy fire (a hazard by the damage), a tire it
               destroys loses the whole wheel; the counter is removed
  spider mines a Spear 1000 loaded with spider mines: they do damage like regular mines (not Spear), but the adjacent band that can
               set them off is 1/2" (2 squares) instead of 1/4"; their own picture, as they can be told apart from a distance
  the dropper  the car that dropped a counter is not affected by it until it has once ended a move clear of the counter and its
               band; after that, coming back sets it off like anyone else
  spikes       over the counter: on 1-4 each tire takes 1d; an adjacent square only: on 1-2. Solid and plasticore tires take half.
               Spikes stay
  explosive spikes  a car that drives over them sets them off: 1d+1 to each tire (solid and plasticore 1d-1); the counter is removed
  oil          not a hazard itself: +D2 to any maneuver or hazard in a phase the car touches it, and -1 to its aimed fire
  pyrophoric oil    oil until a car drives over it: that ignites it into flaming oil (burning from that phase for 25 phases). It is a
               trap: the car that touches it is burned at once, like any car driving through flaming oil
  flaming oil  drops as oil (the oil picture) and ignites 1 phase later; burns 25 phases (5 turns), then is a smoke cloud: a D1 hazard
               driven over, +D2 like oil, 1d-2 to each tire and the underbody; while burning it blocks fire like smoke
  ice          a D2 hazard to hit, +D4 to any maneuver or hazard on it (with oil as well, the worst counts: +D4)
  smoke        -1 to hit for each 1/2" of cloud a line of fire crosses; lasers cannot fire through it at all. Lasts one minute
  paint        as smoke; a car that touches it is at -2 to hit for the rest of the turn and the next three. Removed at the end of the turn
               after the one it was fired in
  flame cloud  drops looking like paint ('unlit_cloud': blocks fire like paint, does not stick); ignites after 1 phase, burns 10 phases
               (2 turns), then is a smoke cloud. Driving into a burning cloud is a D2 hazard and every armor location and tire takes 1d-1
               (a breached location passes it on as a weapon hit)

Ignition and burning out are counted in phases (age_phase, at the start of every phase); paint and smoke are aged at the end of the
turn (age).
  tear gas     as smoke for targeting
  junk         the junk dropper drops two debris counters (debris.py) instead of a counter of its own

Each car checks a counter once: on the phase it first runs over it (a car that starts a move on a counter is not affected by it again).
"""
import math
import random
import re

import damage as _damage
import fire as _fire
from collision import GRID, HALF_W, HALF_H, footprint_from_center, polygons_overlap

PHASES_PER_TURN = 5

KINDS = [                                         # (pattern on the weapon or image name, kind, image, (width px, length px))
    (r'spider', 'spider_mines', 'spider_mines.bmp', (21, 21)),     # 'Spear 1000 MD - Spider Mine': before 'spear'
    (r'spear', 'spear', 'mines.bmp', (21, 21)),
    (r'mine', 'mines', 'mines.bmp', (21, 21)),
    (r'explosive.*spike|spike.*explosive', 'explosive_spikes', 'spikes.bmp', (21, 21)),
    (r'spike', 'spikes', 'spikes.bmp', (21, 21)),
    (r'pyro', 'pyrophoric_oil', 'oil.bmp', (21, 41)),
    (r'flaming[ _]oil', 'flaming_oil', 'flaming_oil.bmp', (21, 41)),
    (r'oil', 'oil', 'oil.bmp', (21, 41)),
    (r'flame[ _]cloud', 'flame_cloud', 'flame_cloud.bmp', (21, 41)),
    (r'smoke', 'smoke', 'smoke.bmp', (21, 41)),
    (r'paint', 'paint', 'paint.bmp', (21, 41)),
    (r'tear', 'tear_gas', 'tear_gas.bmp', (21, 41)),
    (r'ice', 'ice', 'ice.bmp', (21, 41)),
    (r'sand', 'sand', 'sand.bmp', (21, 41)),
    (r'sticky', 'sticky_foam', 'sticky_foam.bmp', (21, 41)),
    (r'junk', 'junk', 'debris.bmp', (21, 21)),
]
MINES = ('mines', 'spear', 'spider_mines')
NEAR_PX = {'spider_mines': 20.0}                  # the 'adjacent' band round a counter: 1 square (1/4") - spider mines 2 squares (1/2")
CLOUDS = ('smoke', 'paint', 'flame_cloud', 'unlit_cloud', 'tear_gas')
HAZARD_D = {'flaming_oil': 1, 'ice': 2, 'flame_cloud': 2}
CONDITION_D = {'oil': 2, 'pyrophoric_oil': 2, 'flaming_oil': 2, 'ice': 4}
OILS = ('oil', 'pyrophoric_oil', 'flaming_oil')
LIFE_TURNS = {'flaming_oil': 5, 'flame_cloud': 2, 'smoke': 60, 'tear_gas': 60}
BURN_PHASES = {'flaming_oil': 25, 'flame_cloud': 10}          # 5 turns and 2 turns, counted from the phase it ignites
UNLIT = {'flaming_oil': ('oil', 'oil.bmp', 'flaming_oil.bmp'),   # dropped as: (kind, picture) until it ignites, then its own picture
         'flame_cloud': ('unlit_cloud', 'paint.bmp', 'flame_cloud.bmp')}


def classify(name):
    """(kind, image name, (width px, length px)) for a weapon or image name; heavy-duty versions are twice the size."""
    n = str(name or '').lower()
    for pat, kind, image, size in KINDS:
        if re.search(pat, n):
            if re.search(r'heavy|\bhd', n):
                size = (size[0] * 2 - 1, size[1] * 2 - 1)
            return kind, image, size
    return None, None, None


def phase_index(key):
    m = re.match(r'^T(\d+)P(\d+)', str(key or ''))
    return (int(m.group(1)) * PHASES_PER_TURN + int(m.group(2))) if m else 0


def counters_in(records):
    out = []
    for r in records:
        if r.get('DroppedWeaponAsset') == 'DroppedWeaponAsset':
            if not r.get('kind'):
                r['kind'] = classify(r.get('name'))[0]
            if r.get('kind'):
                out.append(r)
    return out


def counter_quad(c):
    kind, _, size = classify(c.get('name') or c.get('kind'))
    w = float(c.get('width_px') or (size or (21, 21))[0])
    l = float(c.get('length_px') or (size or (21, 21))[1])
    cx, cy = float(c['local_starting_x_qty']) * GRID, float(c['local_starting_y_qty']) * GRID
    h = math.radians(float(c.get('orientation', 0) or 0))
    fx, fy = math.sin(h), -math.cos(h)
    rx, ry = math.cos(h), math.sin(h)
    return [(cx + sx * w / 2 * rx + sy * l / 2 * fx, cy + sx * w / 2 * ry + sy * l / 2 * fy)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def grown_quad(quad, px):
    """A quad pushed out by px on every side (the 'adjacent squares' round a counter: 1/4" = 10 px)."""
    cx = sum(p[0] for p in quad) / 4
    cy = sum(p[1] for p in quad) / 4
    out = []
    for i, (x, y) in enumerate(quad):
        a, b = quad[(i - 1) % 4], quad[(i + 1) % 4]
        ux, uy = x - a[0], y - a[1]
        vx, vy = x - b[0], y - b[1]
        lu, lv = math.hypot(ux, uy) or 1, math.hypot(vx, vy) or 1
        out.append((x + px * ux / lu + px * vx / lv, y + px * uy / lu + px * vy / lv))
    return out


def start_stage(c):
    """A counter just dropped: flaming oil starts as oil and a flame cloud as an (unsticky) paint-like cloud, set to ignite 1 phase later."""
    if c.get('kind') in UNLIT and not c.get('lit_at'):
        kind, image, lit_image = UNLIT[c['kind']]
        c['ignites'] = {'kind': c['kind'], 'name': lit_image, 'after': 1}
        c.update(kind=kind, name=image)
    return c


def ignite(c, phase_key, why=''):
    """Sets a counter burning from this phase: flaming oil (pyrophoric oil run over, or flaming oil dropped 1 phase ago) or a flame cloud."""
    ig = c.pop('ignites', None) or {'kind': 'flaming_oil', 'name': 'flaming_oil.bmp'}
    c.update(kind=ig['kind'], name=ig['name'], lit_at=re.match(r'^T\d+P\d+', str(phase_key)).group(0))
    if why:
        c['lit_by'] = why
    return c


def age_phase(records, phase_key):
    """The start of a phase: counters due to ignite catch fire; burning ones that have burned their 25 (flaming oil) or 10 (flame cloud)
    phases become smoke clouds of the same size. Changes records in place; returns lines for the log."""
    now = phase_index(phase_key)
    key = re.match(r'^T\d+P\d+', str(phase_key)).group(0)
    log = []
    for c in counters_in(records):
        ig = c.get('ignites')
        if ig and now >= phase_index(c.get('created')) + int(ig.get('after', 1)):
            ignite(c, key)
            log.append(f"{c.get('id')} ignites: {c['kind'].replace('_', ' ')}")
        if c.get('kind') in BURN_PHASES:
            lit = phase_index(c.get('lit_at')) if c.get('lit_at') else phase_index(c.get('created')) + 1     # older counters: lit 1 phase in
            if lit and now >= lit + BURN_PHASES[c['kind']]:
                log.append(f"{c['kind'].replace('_', ' ')} {c.get('id')} has burned out: a smoke cloud")
                c.update(kind='smoke', name='smoke.bmp', created=key, was=c['kind'])
                c.pop('lit_at', None)
    return log


def is_live(c, phase_key):
    """Whether a counter does anything in this phase: flaming oil and flame clouds only once alight; spent ones are smoke."""
    if c.get('lit_at'):
        return True
    kind = c.get('kind')
    created = phase_index(c.get('created'))
    now = phase_index(phase_key)
    if kind in ('flaming_oil', 'flame_cloud') and created and now <= created:
        return False                                  # ignites one phase after it is dropped
    return True


def _point_in(pt, quad):
    x, y = pt
    inside = False
    for i in range(4):
        x1, y1 = quad[i]
        x2, y2 = quad[(i + 1) % 4]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def _dist_to_quad(pt, quad):
    if _point_in(pt, quad):
        return 0.0
    best = float('inf')
    for i in range(4):
        (x1, y1), (x2, y2) = quad[i], quad[(i + 1) % 4]
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((pt[0] - x1) * dx + (pt[1] - y1) * dy) / ((dx * dx + dy * dy) or 1)))
        best = min(best, math.hypot(pt[0] - x1 - t * dx, pt[1] - y1 - t * dy))
    return best


def wheel_points(car_quad, vkind, reversed_trike=False):
    """Where the wheels are on a car outline (footprint_from_center order: corners going round from the front left)."""
    fl, fr, br, bl = car_quad
    mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if vkind == 'cycle':
        return {'front': mid(fl, fr), 'back': mid(bl, br)}
    if vkind == 'trike':
        if reversed_trike:
            return {'front_left': fl, 'front_right': fr, 'back': mid(bl, br)}
        return {'front': mid(fl, fr), 'back_left': bl, 'back_right': br}
    return {'front_left': fl, 'front_right': fr, 'back_left': bl, 'back_right': br, 'middle_left': bl, 'middle_right': br}


def _segment_length_in_quad(p1, p2, quad, samples=60):
    inside = 0
    for i in range(samples):
        t = (i + 0.5) / samples
        if _point_in((p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t), quad):
            inside += 1
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1]) * inside / samples


def line_of_fire(p1_units, p2_units, records, phase_key):
    """The clouds a line of fire crosses (points in map units). Returns (to-hit modifier, blocks lasers, [why])."""
    p1 = (p1_units[0] * GRID, p1_units[1] * GRID)
    p2 = (p2_units[0] * GRID, p2_units[1] * GRID)
    mod, block, why = 0, False, []
    for c in counters_in(records):
        burning_oil = c['kind'] == 'flaming_oil' and is_live(c, phase_key)
        if c['kind'] not in CLOUDS and not burning_oil:
            continue
        length = _segment_length_in_quad(p1, p2, counter_quad(c))
        if length < 2:
            continue
        halves = max(1, math.ceil((length - 1) / 20.0))
        mod -= halves
        block = True
        why.append(f"{c['kind'].replace('_', ' ')} {length / 40:.2g}\"")
    return mod, block, why


def painted_penalty(record, turn):
    """-2 to hit for the rest of the turn a car touched paint and the next three."""
    t = record.get('painted_turn')
    return -2 if t is not None and 0 <= turn - int(t) <= 3 else 0


def on_oil(record, phase_key):
    """Whether the car is on an oil (or flaming oil) slick this phase: -1 to its aimed fire (Firing while on Oil, p.40)."""
    s = record.get('surface') or {}
    m = re.match(r'^T\d+P\d+', str(phase_key or ''))
    return bool(m and s.get('phase') == m.group(0) and set(OILS) & set(s.get('kinds') or []))


# ───────────────────────────────────────── a car's move over the counters ─────────────────────────────────────────
def touched(records, owner, start_quad, path_quads, phase_key):
    """[(counter, how)] for every live counter a move touches: how is 'over' (the outline crosses it) or 'adjacent' (only the 1/4"
    band round it); counters the car was already on at the start of the move are 'stayed' (no new effect, but it is still on them).
    The car that dropped a counter does not touch it until it has once ended a move clear of it (see clear_dropper)."""
    out = []
    for c in counters_in(records):
        if not is_live(c, phase_key):
            continue
        if dropper_exempt(c, owner):
            continue
        cq = counter_quad(c)
        near = grown_quad(cq, NEAR_PX.get(c['kind'], 10.0))
        if polygons_overlap(start_quad, cq):
            out.append((c, 'stayed'))
        elif any(polygons_overlap(q, cq) for q in path_quads):
            out.append((c, 'over'))
        elif c['kind'] in MINES + ('spikes',) and any(polygons_overlap(q, near) for q in path_quads):
            out.append((c, 'adjacent'))
    return out


def dropper_exempt(c, owner):
    """Whether this car is the one that dropped the counter and has not yet driven clear of it: it is not affected by it."""
    return bool(owner) and c.get('deployed_by') == owner and not c.get('dropper_clear')


def clear_dropper(records, owner, end_quad):
    """After a move: a counter this car dropped stops sparing it once the car ends a move clear of the counter and its 1/4" band,
    so driving away and coming back sets it off like anyone else."""
    for c in counters_in(records):
        if dropper_exempt(c, owner) and not polygons_overlap(end_quad, grown_quad(counter_quad(c), NEAR_PX.get(c['kind'], 10.0))):
            c['dropper_clear'] = True


def surface(record, contacts, phase_key):
    """Notes the slick surfaces the car is on this phase ('surface': {'phase', 'kinds', 'extra'}): the extra difficulty they add to any
    maneuver or hazard this phase (oil D2, flaming oil D2, ice D4 - the worst counts)."""
    kinds = sorted({c['kind'] for c, how in contacts if c['kind'] in CONDITION_D and how in ('over', 'stayed')})
    m = re.match(r'^T\d+P\d+', str(phase_key))
    key = m.group(0) if m else str(phase_key)
    if kinds:
        record['surface'] = {'phase': key, 'kinds': kinds, 'extra': max(CONDITION_D[k] for k in kinds)}
    elif (record.get('surface') or {}).get('phase') != key:
        record.pop('surface', None)
    return kinds


def surface_group(kind):
    """Which slick a surface kind belongs to: every kind of oil is one slick ('oil'), ice another. None for anything else."""
    return 'oil' if kind in OILS else ('ice' if kind == 'ice' else None)


def surface_extra(record, phase_key, source='maneuver', exclude=None):
    """Extra difficulty from the slick surfaces the car touched this phase, to every maneuver and hazard: oil (any kind) D2, ice D4.
    Only the worst counts (oil and ice together: +D4). exclude: a slick group ('oil' or 'ice')
    left out - a counter's own hazard does not get its own slick added to it (hitting the ice is a D2, not a D6)."""
    s = record.get('surface') or {}
    m = re.match(r'^T\d+P\d+', str(phase_key or ''))
    if not (m and s.get('phase') == m.group(0)):
        return 0
    worst = {}
    for k in s.get('kinds') or []:
        g = surface_group(k)
        if g and g != exclude and k in CONDITION_D:
            worst[g] = max(worst.get(g, 0), CONDITION_D[k])
    return max(worst.values(), default=0)


def _tire_damage(state, design, amount_fn, tire_ids=None, half_types=()):
    """Damage to tires: amount_fn() per tire. Returns [(tire id, damage, destroyed?)], with the dice used."""
    from road_hazards import tire_types
    types = tire_types(design, state.get('tires') or [])
    out = []
    for t in state.get('tires') or []:
        if t['dp'] <= 0 or (tire_ids is not None and t['id'] not in tire_ids):
            continue
        dmg = max(0, amount_fn())
        if any(h in types.get(t['id'], '').lower() for h in half_types):
            dmg = dmg // 2
        before = t['dp']
        t['dp'] = max(0, t['dp'] - dmg)
        out.append((t['id'], dmg, before > 0 and t['dp'] == 0))
    return out


def effects(record, owner, contacts, car_quad, vkind, reversed_trike, turn, rng=None, phase_key=None):
    """What the counters a car met this move do to it. Changes the record's damage state; returns
    {'events': dice events (no ids), 'hazards': [(D, why, source)], 'blown': [(tire id, whole wheel?)], 'remove': [counter ids],
     'underbody': [(points, why)], 'gunfire_hits': points that count as enemy fire}."""
    rng = rng or _damage.RNG or random.SystemRandom()
    state = record.get('damage_state') or _damage.build_damage_state(record)
    record['damage_state'] = state
    out = {'events': [], 'hazards': [], 'blown': [], 'remove': [], 'underbody': [], 'gunfire_hits': 0, 'side_hits': []}
    path = car_quad if car_quad and isinstance(car_quad[0][0], (tuple, list)) else [car_quad]     # one outline, or the whole path
    wheel_path = [wheel_points(q, vkind, reversed_trike) for q in path]
    seen = record.setdefault('counters_met', {})
    for c, how in contacts:
        if how == 'stayed':
            continue
        cid = c.get('id') or f"{c.get('name')}@{c['local_starting_x_qty']},{c['local_starting_y_qty']}"
        kind = c['kind']
        cq = counter_quad(c)
        if kind == 'pyrophoric_oil':              # a trap: it bursts into flame under the car that touches it, which then drives through it
            if how != 'over':
                continue
            ignite(c, phase_key or f"T{turn}P1", why=owner)
            out['events'].append({'kind': 'pyrophoric oil', 'rolls': [],
                                  'caption': f"{owner} runs over pyrophoric oil ({cid}): it bursts into flame under the car - now flaming oil for 25 phases"})
            kind = 'flaming_oil'
        if kind in MINES:
            wheel_over = any(_point_in(p, cq) for w in wheel_path for p in w.values())
            need = 4 if (how == 'over' and wheel_over) else 2
            die = rng.randint(1, 6)
            boom = die <= need
            label = 'spider mines' if kind == 'spider_mines' else 'mines'
            cap = f"{owner} {'drives over' if need == 4 else 'passes near'} {label} ({cid}): they go off on {need} or less, rolled {die}"
            if not boom:
                out['events'].append({'kind': 'mine', 'rolls': [die], 'caption': cap + ' - nothing'})
                continue
            out['remove'].append(c.get('id'))
            near = [tid for tid in wheel_path[0] if min(_dist_to_quad(w[tid], cq) for w in wheel_path) <= 40.0]
            if kind == 'spear':
                tires = _tire_damage(state, record, lambda: rng.randint(1, 6) - 3, near)
                ub = [rng.randint(1, 6), rng.randint(1, 6)]
                ub_pts = sum(ub) + 3
            else:
                tires = _tire_damage(state, record, lambda: rng.randint(1, 6), near)
                ub = [rng.randint(1, 6), rng.randint(1, 6)]
                ub_pts = sum(ub)
            out['underbody'].append((ub_pts, f"{label} ({cid})"))
            out['gunfire_hits'] += ub_pts + sum(d for _, d, _ in tires)
            out['blown'] += [(tid, True) for tid, _, dead in tires if dead]
            out['events'].append({'kind': 'mine', 'rolls': [die] + ub, 'damage': ub_pts,
                                  'caption': cap + f" - BOOM: {ub_pts} to the underbody"
                                  + (f"; tires {', '.join(f'{t} {d}' for t, d, _ in tires)}" if tires else '')})
        elif kind == 'spikes':
            if seen.get(cid) == turn:
                continue
            need = 4 if how == 'over' else 2
            die = rng.randint(1, 6)
            if die > need:
                out['events'].append({'kind': 'spikes', 'rolls': [die], 'caption': f"{owner} crosses spikes ({cid}): tires hit on {need} or less, rolled {die} - missed"})
                continue
            tires = _tire_damage(state, record, lambda: rng.randint(1, 6), None, half_types=('solid', 'plasticore'))
            out['blown'] += [(tid, False) for tid, _, dead in tires if dead]
            out['events'].append({'kind': 'spikes', 'rolls': [die], 'caption': f"{owner} crosses spikes ({cid}): rolled {die} - each tire takes 1d: "
                                                                             + ', '.join(f"{t} {d}" for t, d, _ in tires)})
        elif kind == 'explosive_spikes':
            if how != 'over':
                continue
            from road_hazards import tire_types
            types = tire_types(record, state.get('tires') or [])
            out['remove'].append(c.get('id'))
            hits = []
            for t in state.get('tires') or []:
                if t['dp'] <= 0:
                    continue
                tough = any(h in types.get(t['id'], '').lower() for h in ('solid', 'plasticore'))
                d = max(0, rng.randint(1, 6) + (-1 if tough else 1))
                before = t['dp']
                t['dp'] = max(0, t['dp'] - d)
                hits.append((t['id'], d))
                if before > 0 and t['dp'] == 0:
                    out['blown'].append((t['id'], False))
            out['events'].append({'kind': 'explosive spikes', 'rolls': [d for _, d in hits],
                                  'caption': f"{owner} sets off explosive spikes ({cid}): 1d+1 to each tire (solid/plasticore 1d-1): "
                                             + ', '.join(f"{t} {d}" for t, d in hits)})
        elif kind == 'flaming_oil':
            tires = _tire_damage(state, record, lambda: rng.randint(1, 6) - 2)
            ub = max(0, rng.randint(1, 6) - 2)
            out['underbody'].append((ub, f"flaming oil ({cid})"))
            out['hazards'].append((HAZARD_D['flaming_oil'], f"flaming oil ({cid})", 'flaming_oil'))
            out['blown'] += [(tid, False) for tid, _, dead in tires if dead]
            record.setdefault('fire_risk', []).append({'turn': turn, 'chance': 2, 'why': 'drove through flaming oil'})
            _fire.add_fire_mod(record, turn, 3, 2, 'drove through flaming oil')        # optional fire rules (burn mods)
            out['events'].append({'kind': 'flaming oil', 'rolls': [], 'caption': f"{owner} drives through flaming oil ({cid}): D1 hazard; 1d-2 to the "
                                  f"underbody ({ub}) and each tire ({', '.join(f'{t} {d}' for t, d, _ in tires)})"})
        elif kind == 'ice':
            out['hazards'].append((HAZARD_D['ice'], f"ice ({cid})", 'ice'))
            out['events'].append({'kind': 'ice', 'rolls': [], 'caption': f"{owner} hits an ice patch ({cid}): D2 hazard, +D4 to maneuvers and hazards on it"})
        elif kind == 'paint':
            record['painted_turn'] = turn
            out['events'].append({'kind': 'paint', 'rolls': [], 'caption': f"{owner} drives into paint ({cid}): -2 to hit for the rest of this turn and the next three"})
        elif kind == 'flame_cloud':
            out['hazards'].append((HAZARD_D['flame_cloud'], f"flame cloud ({cid})", 'flame_cloud'))
            rolls = []
            for side, layers in state['armor'].items():
                r = max(0, rng.randint(1, 6) - 1)
                rolls.append(r)
                if layers['outer']['dp'] + layers['inner']['dp'] > 0:
                    for nm in ('outer', 'inner'):
                        a = min(layers[nm]['dp'], r)
                        layers[nm]['dp'] -= a
                        r -= a
                elif r:
                    out['side_hits'].append((side, r, f"flame cloud ({cid})"))
            tires = _tire_damage(state, record, lambda: rng.randint(1, 6) - 1)
            out['blown'] += [(tid, False) for tid, _, dead in tires if dead]
            record.setdefault('fire_risk', []).append({'turn': turn, 'chance': 2, 'why': 'drove through a flame cloud'})
            _fire.add_fire_mod(record, turn, 3, 1, 'drove through a flame cloud')
            out['events'].append({'kind': 'flame cloud', 'rolls': [], 'caption': f"{owner} drives into a burning flame cloud ({cid}): D2 hazard; 1d-1 to every "
                                  f"armor location ({', '.join(str(r) for r in rolls)}) and tire"})
        seen[cid] = turn
    return out


# ───────────────────────────────────────── counters over time ─────────────────────────────────────────
def age(records, turn):
    """End of a turn: paint fired last turn is cleaned away; flaming oil (5 turns) and flame clouds (2 turns) burn out into smoke clouds;
    smoke lasts a minute. Changes records in place; returns lines for the log."""
    log, keep = [], []
    for r in records:
        if r.get('DroppedWeaponAsset') != 'DroppedWeaponAsset':
            keep.append(r)
            continue
        kind = r.get('kind') or classify(r.get('name'))[0]
        made = re.match(r'^T(\d+)', str(r.get('created') or ''))
        made_turn = int(made.group(1)) if made else None
        if made_turn is None:
            keep.append(r)
            continue
        if kind == 'paint' and turn >= made_turn + 1:
            log.append(f"paint {r.get('id')} washes away")
            continue
        life = LIFE_TURNS.get(kind)
        if kind in ('smoke', 'tear_gas') and turn >= made_turn + life:      # (flaming oil and flame clouds burn out by phase: age_phase)
            log.append(f"{kind} {r.get('id')} has drifted away")
            continue
        keep.append(r)
    records[:] = keep
    return log


def apply_move(snapshot_paths, owner, file_data, start_pose, path_quads, phase_file, speed, rng=None, travel_heading=None):
    """A finished move against the dropped-weapon counters on the map: the surfaces it is on this phase, and the effects of every
    counter it met (applied to the snapshot, with hazards and control rolls). The dice go into a DroppedRecord (ids 'T1P3M-W1' ...).
    start_pose: (x_qty, y_qty, orientation) before the move; path_quads: the car's outline along the move (road_hazards.move_path)."""
    import handling
    import vehicle
    from damage_io import apply_damage_orders, read_snapshot, write_snapshot
    rng = rng or _damage.RNG or random.SystemRandom()
    counters = counters_in(file_data)
    if not counters:
        return None
    path = snapshot_paths.get(owner)
    record, wrapped = read_snapshot(path) if path else (None, False)
    if record is None:
        return None
    key = re.match(r'^T\d+P\d+', str(phase_file)).group(0)
    turn = int(key[1:].split('P')[0])
    start_quad = footprint_from_center(start_pose[0] * GRID + HALF_W, start_pose[1] * GRID + HALF_H, float(start_pose[2]))
    contacts = touched(file_data, owner, start_quad, path_quads, key)
    if path_quads:
        clear_dropper(file_data, owner, path_quads[-1])
    kinds = surface(record, contacts, key)
    if not any(how != 'stayed' for _, how in contacts):
        write_snapshot(path, record, wrapped)
        return None
    vk = vehicle.kind(record)
    fx = effects(record, owner, contacts, path_quads, vk, vehicle.is_reversed_trike(record), turn, rng, phase_key=key)
    ctx = handling.Ctx(phase_file, handling.next_control_id(file_data), rng)
    ctx.travel_heading = float(start_pose[2]) if travel_heading is None else travel_heading
    lost = False
    for d, why, kind in fx['hazards']:            # each counter's hazard, plus the other slicks the car is on (not its own)
        lost = handling.lose_handling(record, owner, d, 'hazard', speed, why, ctx, exclude_surface=surface_group(kind)) or lost
    if fx['gunfire_hits']:
        d = handling.hazard_for_gunfire(fx['gunfire_hits'])
        if d:
            lost = handling.lose_handling(record, owner, d, 'hazard', speed, f"mine explosion ({fx['gunfire_hits']} hits)", ctx) or lost
    for tid, whole in fx['blown']:
        handling.tire_blowouts(record, owner, [tid], speed, ctx, whole_wheel=whole)
    write_snapshot(path, record, wrapped)
    orders = [{'owner': owner, 'side': 'underbody', 'points': p, 'source': 'gunfire', 'natural_sixes': 0, 'why': why}
              for p, why in fx['underbody'] if p > 0]
    orders += [{'owner': owner, 'side': side, 'points': p, 'source': 'gunfire', 'natural_sixes': 0, 'why': why}
               for side, p, why in fx['side_hits'] if p > 0]
    reports = apply_damage_orders(snapshot_paths, orders, phase_file=phase_file, file_data=file_data) if orders else []
    if fx['remove']:
        gone = set(i for i in fx['remove'] if i)
        file_data[:] = [r for r in file_data if not (r.get('DroppedWeaponAsset') == 'DroppedWeaponAsset' and r.get('id') in gone)]
    base = str(phase_file).rsplit('.', 1)[0]
    n = 1 + sum(len(r.get('dice') or []) for r in file_data if r.get('DroppedRecord') == 'DroppedRecord')
    dice = []
    for ev in fx['events']:
        rolls = ev.get('rolls') or []
        dice.append(dict({'between': [owner], 'expression': f"{len(rolls)}d6", 'count': len(rolls), 'modifier': 0,
                          'total': sum(rolls), 'damage': 0}, **ev, id=f"{base}-W{n + len(dice)}"))
    rec = {'DroppedRecord': 'DroppedRecord', 'owner': owner, 'phase_key': key, 'surface': kinds,
           'counters': [c.get('id') for c, how in contacts if how != 'stayed'], 'removed': fx['remove'],
           'damage': reports, 'dice': dice}
    file_data.append(rec)
    for d in dice:
        print(f"[DICE] {d['id']}: {d['caption']}")
    if ctx.events or ctx.log:
        handling.finish(file_data, owner, ctx, 'dropped weapons', lost)
    return rec

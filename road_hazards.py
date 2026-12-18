"""
road_hazards.py - a car driving over debris and obstacle counters (rulebook p.19, "Hitting Debris" / "Hitting Obstacles").

Pure rules plus the snapshot update; the server calls road_hazards_for_move() once a move has been resolved.

  * A car hits a counter the first time any part of it touches the counter during a move. A car that STARTS a move on top of a
    counter is not affected by it: it has already been hit (or it was dropped there).
  * Debris: once per phase, however many debris counters the car crosses. Obstacles: every obstacle counts, each once per phase.
  * Each hit rolls 1d-3 for every tire (a roll of 1-3 does nothing). Solid tires are immune to DEBRIS (an obstacle still hurts
    them); plasticore tires take damage until 4 points have reached the core, then no more.
  * Debris is a D1 hazard and an obstacle a D3 hazard: the car's handling ('hc' in its snapshot, the same value a bend lowers)
    drops by 1 or 3, and the Control Table decides whether a control roll is needed (handling.py). A tire reduced to 0 is a
    blowout (handling.tire_blowouts).
  * A car pushed or turned by a collision is checked along the path it was dragged (pushed_path).
  * The car that produced a counter is not affected by it while it is still sitting on it - the counter lands under or next
    to the car that was hit. Once that car has been clear of it at the start of a move, it is open season: driving back
    through it counts like anyone else's.
"""
import math
import random

import damage as _damage
import handling
from collision import GRID, HALF_W, HALF_H, _rotate_about, footprint_from_center, maneuver_pose, polygons_overlap
from damage import build_damage_state, has_ramplate
from damage_io import read_snapshot, write_snapshot
from debris import _corners as counter_quad, counters_in, phase_key

HAZARD_DIFFICULTY = {'debris': 1, 'obstacle': 3}      # D1 / D3: handling drops by this much
TIRE_DIE_MINUS = 3                                    # 1d-3 per tire
PLASTICORE_CORE_POINTS = 4                            # a plasticore tire takes damage until 4 points have reached the core
PATH_SAMPLES = 32                                     # car poses checked along a move (a full move is 40 px: about 1 px apart)


# ───────────────────────────────────────── where the car went ─────────────────────────────────────────
def move_path(start_x, start_y, start_h, maneuver, res):
    """The car's outline (px quads) along the move it really made: the maneuver up to where it stopped, then its final pose
    (a sideswipe's swing or a conformed stop end there). res is resolve_move()'s result."""
    cx0, cy0 = start_x * GRID + HALF_W, start_y * GRID + HALF_H
    pose = maneuver_pose(maneuver, cx0, cy0, float(start_h))
    stop = float(res.get('stop_fraction', 1.0) if res else 1.0)
    quads = [footprint_from_center(*pose(stop * i / PATH_SAMPLES, False))
             for i in range(PATH_SAMPLES + 1)]
    end = (res or {}).get('end')
    if end:
        quads.append(footprint_from_center(float(end['x']) * GRID + HALF_W, float(end['y']) * GRID + HALF_H, float(end['orientation'])))
    return quads


def pushed_path(push, samples=PATH_SAMPLES):
    """The outline (px quads) of a car that a collision pushed or turned, from where it was to where it ended:
    a pivot turns it about the pivot corner, a push slides it straight. push is one entry of resolve_move()'s 'pushed'."""
    st, en = push['start'], push['end']
    cx0, cy0 = float(st['x']) * GRID + HALF_W, float(st['y']) * GRID + HALF_H
    h0 = float(st['orientation'])
    quads = []
    if push.get('direction') == 'pivot' and push.get('pivot'):
        px, py = push['pivot']
        rot = float(push.get('rotation', 0))
        for i in range(samples + 1):
            deg = rot * i / samples
            cx, cy = _rotate_about(cx0, cy0, px, py, deg)
            quads.append(footprint_from_center(cx, cy, h0 + deg))
    else:
        dx, dy = float(push.get('dx_px', 0)), float(push.get('dy_px', 0))
        for i in range(samples + 1):
            f = i / samples
            quads.append(footprint_from_center(cx0 + dx * f, cy0 + dy * f, h0))
    quads.append(footprint_from_center(float(en['x']) * GRID + HALF_W, float(en['y']) * GRID + HALF_H, float(en['orientation'])))
    return quads


def hits_this_phase(records, owner, key):
    """(counter ids this car has already hit this phase, whether it has already hit debris this phase)."""
    ids, debris = set(), False
    for r in records:
        if r.get('HazardRecord') == 'HazardRecord' and r.get('owner') == owner and r.get('phase_key') == key:
            ids.add(r.get('counter'))
            debris = debris or r.get('kind') == 'debris'
    return ids, debris


def counters_hit(counters, owner, start_quad, path_quads, already_ids=(), debris_already=False):
    """The counters a move hits, in the order given. Marks a counter 'creator_clear' once the car that produced it has left it.
    counters: the Debris/Obstacle records that were on the map BEFORE the move (counters the move itself produced never count)."""
    hits, debris_hit = [], bool(debris_already)
    for c in counters:
        cq = counter_quad(c)
        on_at_start = polygons_overlap(start_quad, cq)
        if c.get('from_car') == owner and not c.get('creator_clear'):
            if on_at_start:
                continue                                   # its own counter, still underneath it: no effect
            c['creator_clear'] = True                      # it has left its own counter: open season from now on
        if on_at_start or c.get('id') in already_ids:
            continue
        if not any(polygons_overlap(q, cq) for q in path_quads):
            continue
        if c.get('kind') == 'debris':
            if debris_hit:
                continue                                   # debris is hit only once per phase
            debris_hit = True
        hits.append(c)
    return hits


# ───────────────────────────────────────── what it does to the car ─────────────────────────────────────────
def tire_types(design, tires):
    """{tire id: tire type name} from the design: front tires use self.selected_front_tire, the others self.selected_rear_tire
    (a design that lists all its tires as front tires uses the front type for every one)."""
    front = str(design.get('self.selected_front_tire') or 'Tires')
    rear = str(design.get('self.selected_rear_tire') or front)
    rear_qty = _damage._int(design.get('self.var_rear_tire_qty'))
    front_qty = _damage._int(design.get('self.var_front_tire_qty'))
    out = {}
    for t in tires:
        if rear_qty == 0:
            out[t['id']] = front
        elif front_qty == 0:
            out[t['id']] = rear
        else:
            out[t['id']] = front if t['id'].startswith('front') else rear
    return out


def roll_hazard(state, design, kind, rng=None):
    """One debris or obstacle hit: 1d-3 to each tire. Changes state['tires']; returns one entry per tire:
    {'tire', 'type', 'roll' (None when immune), 'damage', 'before', 'after', 'note'} and the dice rolled, in tire order."""
    rng = rng or _damage.RNG or random.SystemRandom()
    types = tire_types(design, state.get('tires') or [])
    out, dice = [], []
    for t in state.get('tires') or []:
        ttype = types.get(t['id'], 'Tires')
        entry = {'tire': t['id'], 'type': ttype, 'roll': None, 'damage': 0, 'before': t['dp'], 'after': t['dp'], 'note': ''}
        low = ttype.lower()
        if t['dp'] <= 0:
            entry['note'] = 'already destroyed'
        elif kind == 'debris' and 'solid' in low:
            entry['note'] = 'solid tire: immune to debris'
        else:
            roll = rng.randint(1, 6)
            dice.append(roll)
            dmg = max(0, roll - TIRE_DIE_MINUS)
            if 'plasticore' in low:
                core = t.get('core_taken', 0)
                dmg = min(dmg, max(0, PLASTICORE_CORE_POINTS - core))
                t['core_taken'] = core + dmg
                if t['core_taken'] >= PLASTICORE_CORE_POINTS:
                    entry['note'] = 'plasticore: core exposed, no more damage'
            t['dp'] = max(0, t['dp'] - dmg)
            entry.update(roll=roll, damage=dmg, after=t['dp'])
            if t['dp'] == 0 and entry['before'] > 0:
                entry['note'] = 'TIRE DESTROYED'
        out.append(entry)
    return out, dice


_SHORT = {'front_left': 'FL', 'front_right': 'FR', 'back_left': 'BL', 'back_right': 'BR', 'middle_left': 'ML', 'middle_right': 'MR',
          'front': 'F', 'back': 'B'}


def road_hazards_for_move(snapshot_path, owner, file_data, counters_before, start_pose, maneuver, res, phase_file,
                          rng=None, first_id=None, path=None, speed=None, how='drives over', travel_heading=None):
    """Checks one finished move against the debris and obstacles that were on the map before it, applies every hit to the car's
    snapshot (tire damage, handling, control roll, blowouts), and appends a HazardRecord per hit to file_data (its dice, and the
    control roll's in a ControlRecord, are shown to every player).
    start_pose: (x_qty, y_qty, orientation) before the move. path: the car's outline along the way, when it did not drive a
    maneuver (a car dragged by a collision: pushed_path); speed: for the control roll (default: its CarPosition speed).
    Returns the HazardRecords added."""
    if not counters_before:
        return []
    key = phase_key(phase_file)
    start_quad = footprint_from_center(start_pose[0] * GRID + HALF_W, start_pose[1] * GRID + HALF_H, float(start_pose[2]))
    if path is None:
        path = move_path(start_pose[0], start_pose[1], start_pose[2], maneuver, res)
    already, debris_already = hits_this_phase(file_data, owner, key)
    hits = counters_hit(counters_before, owner, start_quad, path, already, debris_already)
    if not hits:
        return []

    record, wrapped = read_snapshot(snapshot_path)
    if record is None:
        print(f"[HAZARD] {owner}: snapshot unreadable, {len(hits)} hit(s) not applied")
        return []
    state = record.get('damage_state') or build_damage_state(record)
    if 'ramplate' not in state:
        state['ramplate'] = {'working': True} if has_ramplate(record) else None
    prefix = f"{str(phase_file).rsplit('.', 1)[0]}-"
    if first_id is None:
        first_id = 1 + sum(len(r.get('dice') or []) for r in file_data if r.get('HazardRecord') == 'HazardRecord')
    if speed is None:
        car = next((r for r in reversed(file_data) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == owner), {})
        speed = int(float(car.get('current_speed', 0) or 0))
    added, ctx, lost_any = [], handling.Ctx(phase_file, handling.next_control_id(file_data), rng), False
    ctx.travel_heading = float(start_pose[2]) if travel_heading is None else travel_heading   # a skid goes the way the car was going
    for c in hits:
        kind = c.get('kind', 'debris')
        tires_before = [dict(t) for t in state.get('tires') or []]
        tires, dice = roll_hazard(state, record, kind, rng)
        d = HAZARD_DIFFICULTY.get(kind, 1)
        hc_before = handling.handling_status(record)
        hc_after = max(handling.STATUS_FLOOR, hc_before - d)
        what = 'an obstacle' if kind == 'obstacle' else 'debris'
        tire_text = ', '.join(f"{_SHORT.get(t['tire'], t['tire'])} {t['roll']}-3={t['damage']}" + (' DESTROYED' if t['note'] == 'TIRE DESTROYED' else '')
                              for t in tires if t['roll'] is not None)
        immune = [t for t in tires if t['roll'] is None and t['note'] != 'already destroyed']
        caption = (f"{owner} {how} {what} ({c.get('id')}): D{d} hazard, handling {hc_before:g} -> {hc_after:g}"
                   + (f"; tires 1d-3 each: {tire_text}" if tire_text else '')
                   + (f"; {immune[0]['type']} immune to debris" if immune and not tire_text else ''))
        events = []
        if dice:
            events.append({'id': f"{prefix}H{first_id}", 'kind': 'hazard', 'between': [owner], 'expression': f"{len(dice)}d6",
                           'count': len(dice), 'modifier': -TIRE_DIE_MINUS, 'rolls': dice, 'total': sum(dice),
                           'damage': sum(t['damage'] for t in tires), 'caption': caption})
            first_id += 1
        rec = {'HazardRecord': 'HazardRecord', 'owner': owner, 'phase_key': key, 'counter': c.get('id'), 'kind': kind,
               'from_car': c.get('from_car'), 'difficulty': d, 'hc_before': hc_before, 'hc_after': hc_after,
               'tires': tires, 'dice': events, 'caption': caption}
        file_data.append(rec)
        added.append(rec)
        print(f"[HAZARD] {caption}")
        # the hazard lowers handling and may cost control (Crash Table 2); a tire that went to 0 is a blowout
        lost_any = handling.lose_handling(record, owner, d, 'hazard', speed, f"{what} ({c.get('id')})", ctx) or lost_any
        blown = handling.destroyed_tires(tires_before, state)
        if blown:
            handling.tire_blowouts(record, owner, blown, speed, ctx)
    record['damage_state'] = state
    write_snapshot(snapshot_path, record, wrapped)
    if ctx.log:
        handling.finish(file_data, owner, ctx, 'debris and obstacles', lost_any)
    return added

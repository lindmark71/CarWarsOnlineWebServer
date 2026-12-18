"""
handling.py - handling status, control rolls, crash tables, tire blowouts and end-of-turn recovery (rulebook pp.7-14).

The car's handling lives in its player snapshot: 'hc' is the handling STATUS (it goes down with every maneuver and hazard) and
'max_hc' the handling CLASS (what the status recovers to; a lost tire lowers it for good).

    lose_handling(...)        a maneuver or hazard lowers the status, then the Control Table decides whether a control roll is
                              needed; a failed roll (or an XX) goes to Crash Table 1 (maneuvers) or Crash Table 2 (hazards)
    tire_blowouts(...)        a tire reduced to 0: handling status to -6 at once, handling class -2, and a control roll
    handling_event(...)       the two above for one car, read from and written back to its snapshot, with the dice recorded in
                              a ControlRecord in the phase file so every player's page animates them
    recover_handling(record)  end of turn: the status goes back up by the handling class (at least 1), never above the class

What a crash result does that only changes numbers is applied here: speed lost, tire damage, the to-hit penalty for the rest
of the turn. What moves the car on the map (skids, fishtails, spinouts, rolls, vaults) is recorded in the snapshot's
'pending_crash' and carried out by crash_motion.py at the start of the car's next move in a later phase.
roll_reflexes(...) is the reflex roll each driver makes once, at the start of the game.
"""
import math
import random

import damage as _damage
import vehicle
from damage import build_damage_state, has_ramplate
from damage_io import read_snapshot, write_snapshot
from game_tables import CONTROL_COLUMNS, CONTROL_TABLE

STATUS_FLOOR = -6                    # handling status never goes below -6 (but a car at -6 still rolls for every new hazard)
TIRE_LOSS_CLASS_DROP = 2             # losing the last tire on a corner: handling class -2 for good ...
WHEEL_LOSS_CLASS_DROP = 3            # ... -3 if the whole wheel went (mines, grenades, gunfire); and -3 once any wheel of a doubled corner is lost


def _num(value, default=0.0):
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return float(default)


def _fmt(v):
    v = float(v)
    return str(int(v)) if v.is_integer() else str(round(v, 1))


def handling_class(record):
    return _num(record.get('max_hc'), _num(record.get('hc'), 0))


def handling_status(record):
    return _num(record.get('hc'), handling_class(record))


# ───────────────────────────────────────── Control Table ─────────────────────────────────────────
def control_row(speed):
    """The Control Table row for a speed (as a size): None below 5 mph (no roll needed); over 300 mph uses the last row."""
    s = abs(float(speed or 0))
    if s < 5:
        return None
    rows = sorted(CONTROL_TABLE.items())
    for (lo, hi), row in rows:
        if s <= hi:
            return row
    return rows[-1][1]


def control_cell(speed, status):
    """'safe', 'XX', or the number a 1d6 control roll needs, for a speed and a handling status."""
    row = control_row(speed)
    if row is None:
        return 'safe'
    col = int(max(STATUS_FLOOR, min(7, math.floor(float(status)))))
    return row['results'][CONTROL_COLUMNS.index(col)]


def crash_modifier(speed):
    row = control_row(speed)
    return row['modifier'] if row else -3


# ───────────────────────────────────────── Crash Tables ─────────────────────────────────────────
# (highest total, name, effects). fire: -3 / -6 to hit for the rest of the turn, or 'none' (no aimed fire this turn).
CRASH_TABLE_1 = [
    (2,  'trivial skid',  {'fire': -3, 'skid': 10, 'move': 'skids 1/4" the way it was going, keeping its facing'}),
    (4,  'minor skid',    {'fire': -6, 'speed': -5, 'skid': 20, 'move': 'skids 1/2" the way it was going, keeping its facing'}),
    (6,  'moderate skid', {'fire': -6, 'speed': -10, 'tires': 1, 'skid': 30, 'next_skid': 10, 'move': 'skids 3/4" the way it was going; a trivial skid on its next move'}),
    (8,  'severe skid',   {'fire': 'none', 'speed': -20, 'tires': 2, 'skid': 40, 'next_skid': 20, 'move': 'skids 1" the way it was going; a minor skid on its next move'}),
    (10, 'spinout',       {'fire': 'none', 'tires': '1d', 'motion': 'spinout', 'move': 'spins 90 degrees and moves 1" each phase it moves, slowing 20 mph a turn until it stops'}),
    (12, 'rolls',         {'fire': 'none', 'motion': 'roll', 'move': 'turns sideways and rolls: 1" and a quarter roll each phase, 1d to each side it lands on, slowing 20 mph a turn'}),
    (14, 'rolls and may burn', {'fire': 'none', 'burn': True, 'motion': 'roll', 'move': 'turns sideways and rolls (see 11-12); burning on a 4-6'}),
    (99, 'vaults',        {'fire': 'none', 'motion': 'vault', 'move': 'vaults into the air 1d inches and lands rolling; the vaulting tires take 3d'}),
]
CRASH_TABLE_2 = [
    (4,  'minor fishtail', {'fire': -3, 'fishtail': 1, 'move': 'fishtails: the back swings 1 square (1/4") to one side'}),
    (8,  'major fishtail', {'fire': -6, 'fishtail': 2, 'move': 'fishtails: the back swings 2 squares (1/2") to one side'}),
    (10, 'minor fishtail, then Crash Table 1', {'fire': 'none', 'then_table_1': True, 'fishtail': 1, 'move': 'fishtails 1 square'}),
    (14, 'major fishtail, then Crash Table 1', {'fire': 'none', 'then_table_1': True, 'fishtail': 2, 'move': 'fishtails 2 squares'}),
    (99, 'major and minor fishtail, then Crash Table 1', {'fire': 'none', 'then_table_1': True, 'fishtail': 3, 'move': 'fishtails 3 squares'}),
]


def crash_entry(table, total):
    for top, name, effects in (CRASH_TABLE_1 if table == 1 else CRASH_TABLE_2):
        if total <= top:
            return name, effects
    return None, {}


# ───────────────────────────────────────── one car's handling, in memory ─────────────────────────────────────────
class Ctx:
    """What a run of rolls needs: the dice, the phase file's id prefix and turn, the next dice id number, and what happened."""
    def __init__(self, phase_file, first_id=1, rng=None):
        base = str(phase_file or '').rsplit('.', 1)[0]
        self.prefix = f"{base}-"
        self.turn = int(base[1:].split('P')[0]) if base.startswith('T') and 'P' in base else 0
        self.next_id = first_id
        self.rng = rng or _damage.RNG or random.SystemRandom()
        self.events = []                  # dice for the page, in order
        self.log = []                     # one line per thing that happened
        self.speed_delta = 0              # speed lost to crash results (applied to the CarPosition by the caller)
        self.phase = base[:-1] if base[-1:] in ('M', 'C') else base      # 'T1P3': a crash result moves the car in a LATER phase
        self.travel_heading = None        # the way the car was going before the maneuver or hazard (None: its facing when it moves)
        self.spin_dir = None              # a fishtail's direction, which a spinout that follows it keeps (+1 clockwise, -1 not)

    def event(self, owner, kind, rolls, caption, **extra):
        ev = {'id': f"{self.prefix}K{self.next_id}", 'kind': kind, 'between': [owner], 'expression': f"{len(rolls)}d6",
              'count': len(rolls), 'modifier': 0, 'rolls': list(rolls), 'total': sum(rolls), 'damage': 0, 'caption': caption}
        ev.update(extra)
        self.next_id += 1
        self.events.append(ev)
        return ev


def _state(record):
    state = record.get('damage_state') or build_damage_state(record)
    if 'ramplate' not in state:
        state['ramplate'] = {'working': True} if has_ramplate(record) else None
    record['damage_state'] = state
    return state


def _set_fire_penalty(record, turn, fire):
    """The worst aimed-fire penalty from losing control this turn: -3, -6, or 'none' (no aimed fire)."""
    cur = record.get('fire_penalty') or {}
    if cur.get('turn') != turn:
        cur = {'turn': turn, 'modifier': 0, 'no_fire': False}
    if fire == 'none':
        cur['no_fire'] = True
    else:
        cur['modifier'] = min(cur.get('modifier', 0), int(fire))
    record['fire_penalty'] = cur


def lose_handling(record, owner, d, source, speed, why, ctx, set_to=None, crash_extra=0, conditions=True, exclude_surface=None):
    """Lowers the handling status by d (or straight to set_to) and makes the control roll for it.
    source: 'maneuver' (a loss of control goes to Crash Table 1) or 'hazard' (Crash Table 2). Returns True if control was lost."""
    before = handling_status(record)
    if set_to is None and d > 0 and conditions:
        extra, extra_why = condition_extra(record, ctx.phase, source, exclude_surface)
        if extra:
            d += extra
            why = f"{why} (+D{_fmt(extra)}: {extra_why})"
    spoiler, airdam = aero(record)
    if set_to is None and d > 0 and source == 'maneuver' and spoiler and airdam and abs(int(speed or 0)) >= AERO_SPEED:
        d = max(0, d - 1)                              # a spoiler AND an airdam: maneuvers at 60 mph or more are 1 easier
        why = f"{why} (-D1: spoiler and airdam)"
    after = max(STATUS_FLOOR, before - d) if set_to is None else max(STATUS_FLOOR, min(before, set_to))
    record['hc'] = _fmt(after)
    if set_to is None and d > 0:                       # the same-phase fire penalty (rulebook p.39): the D of every maneuver and hazard
        tally = record.get('phase_difficulty') or {}
        if tally.get('phase') != ctx.phase:
            tally = {'phase': ctx.phase, 'd': 0}
        tally['d'] = float(tally['d']) + float(d)
        record['phase_difficulty'] = tally
    what = f"D{_fmt(d)} {source}" if set_to is None else source
    ctx.log.append(f"{owner}: {why} ({what}): handling {_fmt(before)} -> {_fmt(after)}")
    hc_bonus = 1 if (spoiler or airdam) and abs(int(speed or 0)) > AERO_SPEED else 0     # a spoiler or airdam: HC +1 above 60 mph
    cell = control_cell(speed, after + hc_bonus)
    head = f"{owner}: {why} - handling {_fmt(before)} -> {_fmt(after)} at {abs(int(speed or 0))} mph" + (" (+1 spoiler/airdam)" if hc_bonus else '')
    if cell == 'safe':
        ctx.log.append(f"{owner}: control table says safe")
        return False
    if cell == 'XX':
        ctx.log.append(f"{owner}: control table XX - control lost")
        ctx.event(owner, 'control', [], f"{head}: XX - LOST CONTROL")
        lost = True
    else:
        roll = ctx.rng.randint(1, 6)
        lost = roll < int(cell)
        ctx.event(owner, 'control', [roll], f"{head}: control roll needs {cell}+, rolled {roll} - " + ('LOST CONTROL' if lost else 'kept control'),
                  needed=int(cell), kept=not lost)
    if lost:
        crash(record, owner, 1 if source == 'maneuver' else 2, speed, ctx, difficulty=d if set_to is None else None, extra=crash_extra)
    return lost


AERO_SPEED = 60


def aero(record):
    """(spoiler working, airdam working) from the damage state, or from the design before anything has been hit."""
    import damage as _dmg
    state = record.get('damage_state')
    if not isinstance(state, dict) or 'aero' not in state:
        state = _dmg.add_accessories({'tires': (state or {}).get('tires') or []}, record)
    return _dmg.aero_working(state)


def condition_extra(record, phase_key, source='maneuver', exclude_surface=None):
    """Road and weather conditions that add to the difficulty of every maneuver and hazard (rulebook p.12): an oil, flaming oil or ice
    counter the car is on this phase (dropped.surface_extra) and the game's weather/road surface ('conditions_extra' in the snapshot,
    set from the game's conditions). Returns (extra D, why)."""
    import dropped
    parts = []
    s = dropped.surface_extra(record, phase_key, source, exclude_surface)
    if s:
        kinds = [k for k in (record.get('surface') or {}).get('kinds') or [] if dropped.surface_group(k) not in (None, exclude_surface)]
        parts.append((s, ' / '.join(kinds).replace('_', ' ')))
    if record.get('conditions'):                       # the game's weather and road surface (conditions.py)
        import conditions
        w, why = conditions.extra_difficulty(record['conditions'], source)
        if w:
            parts.append((w, why))
    return sum(p for p, _ in parts), ', '.join(n for _, n in parts)


def crash_roll_modifier(record, speed, difficulty=None, extra=0):
    """2d6 + the Control Table's speed modifier - the driver's Driver skill + (difficulty - 3) of the maneuver or hazard that caused it
    (rulebook p.13), + any extra (braking: +1 per 20 mph of deceleration). Returns (total modifier, [(why, value)])."""
    parts = [('speed', crash_modifier(speed))]
    skill = effective_driver_skill(record)
    if skill:
        parts.append(('driver skill', -skill))
    if difficulty is not None:
        parts.append((f'D{_fmt(difficulty)}', int(math.ceil(float(difficulty))) - 3))
    if extra:
        parts.append(('extra', int(extra)))
    return sum(v for _, v in parts), parts


def crash(record, owner, table, speed, ctx, difficulty=None, extra=0):
    """Rolls on a Crash Table (2d6 + crash_roll_modifier) and applies what can be applied."""
    dice = [ctx.rng.randint(1, 6), ctx.rng.randint(1, 6)]
    mod, _ = crash_roll_modifier(record, speed, difficulty, extra)
    total = sum(dice) + mod
    name, fx = crash_entry(table, total)
    parts = []
    if fx.get('speed'):
        ctx.speed_delta += fx['speed']
        parts.append(f"speed {fx['speed']} mph")
    destroyed = []
    if fx.get('tires'):
        state = _state(record)
        for t in state.get('tires') or []:
            if t['dp'] <= 0:
                continue
            dmg = fx['tires'] if fx['tires'] != '1d' else ctx.rng.randint(1, 6)
            t['dp'] = max(0, t['dp'] - dmg)
            if t['dp'] == 0:
                destroyed.append(t['id'])
        parts.append(f"each tire takes {fx['tires']}")
    if fx.get('fire') is not None:
        _set_fire_penalty(record, ctx.turn, fx['fire'])
        parts.append('no more aimed fire this turn' if fx['fire'] == 'none' else f"aimed fire {fx['fire']} for the rest of the turn")
    if fx.get('burn'):
        b = ctx.rng.randint(1, 6)
        if b >= 4:
            record['burning'] = True
        parts.append(f"burning roll {b}: " + ('ON FIRE' if b >= 4 else 'not burning'))
    if fx.get('motion') == 'vault':                    # the tires on one side (or the front) launch it: 3d each
        state = _state(record)
        side = ctx.rng.choice(('left', 'right', 'front'))
        for t in state.get('tires') or []:
            if t['dp'] > 0 and side in t['id']:
                dmg = sum(ctx.rng.randint(1, 6) for _ in range(3))
                t['dp'] = max(0, t['dp'] - dmg)
                parts.append(f"{t['id'].replace('_', ' ')} tire takes {dmg}")
                if t['dp'] == 0:
                    destroyed.append(t['id'])
    if fx.get('move'):
        entry = {'turn': ctx.turn, 'phase': ctx.phase, 'table': table, 'result': name, 'effect': fx['move'],
                 'travel_heading': ctx.travel_heading, 'speed': abs(int(float(speed or 0)))}
        if fx.get('fishtail'):
            if ctx.spin_dir is None:
                ctx.spin_dir = ctx.rng.choice((1, -1))
            entry.update(kind='fishtail', squares=fx['fishtail'], dir=ctx.spin_dir)
            fx_move = f"fishtails {fx['fishtail']} square{'s' if fx['fishtail'] > 1 else ''} - the back swings " + ('left' if ctx.spin_dir > 0 else 'right')
        elif fx.get('skid'):
            entry.update(kind='skid', px=fx['skid'], next_px=fx.get('next_skid', 0))
            fx_move = fx['move']
        else:
            d = ctx.spin_dir if ctx.spin_dir is not None else ctx.rng.choice((1, -1))
            entry.update(kind=fx['motion'], dir=d)
            if fx['motion'] == 'vault':
                entry['inches'] = ctx.rng.randint(1, 6)
            fx_move = fx['move'] + (f" ({entry['inches']}\")" if fx['motion'] == 'vault' else '')
        pend = record.get('pending_crash') or []
        pend.append(entry)
        record['pending_crash'] = pend[-8:]
        parts.append(f"{fx_move} - at the start of its next move")
    ctx.event(owner, 'crash', dice, f"{owner} - Crash Table {table}: {sum(dice)}{mod:+d} = {total}: {name.upper()}; " + '; '.join(parts),
              table=table, result=name)
    ctx.log.append(f"{owner}: Crash Table {table} {sum(dice)}{mod:+d}={total}: {name}")
    if destroyed:
        tire_blowouts(record, owner, destroyed, speed, ctx, roll_control=False)   # already out of control: no further roll
    if fx.get('then_table_1'):
        crash(record, owner, 1, speed, ctx, difficulty, extra)


def tire_blowouts(record, owner, destroyed_ids, speed, ctx, roll_control=True, whole_wheel=False):
    """Tires just reduced to 0 (rulebook p.12). Tires are grouped by wheel position (vehicle.corner_of: a six-wheeler's middle
    tires share the back corners):
      * losing a tire while others on that corner are intact: the first of a pair is a D2 hazard, later ones D3;
      * a corner with more than one wheel costs handling class 3 the first time any of its wheels goes;
      * losing the last tire on a corner: handling status -6 at once (and a control roll - it is a hazard); a single-wheel corner
        also costs handling class 2 (3 if the whole wheel went: whole_wheel, from mines, grenades or gunfire);
      * wheels gone from two corners - or ONE on a cycle or trike - and the vehicle goes to Crash Table 1 and can no longer steer,
        accelerate or brake ('lost_two_corners'), slowing 30 mph a turn."""
    state = _state(record)
    by_corner = vehicle.corners(state)
    lost = record.get('lost_tires') or []
    lost_wheels = record.get('lost_wheels') or []
    class_paid = record.get('corner_class_loss') or []
    lost_corners = record.get('lost_corners') or []
    vk = vehicle.kind(record)
    for tid in destroyed_ids:
        if tid in lost:
            continue
        lost.append(tid)
        if whole_wheel:
            lost_wheels.append(tid)
        corner = vehicle.corner_of(tid)
        on_corner = by_corner.get(corner, [])
        intact = [t for t in on_corner if t['dp'] > 0 and t['id'] not in lost]
        label = tid.replace('_', ' ')
        what = 'wheel' if whole_wheel else 'tire'
        if len(on_corner) > 1 and corner not in class_paid:
            cls_before = handling_class(record)
            record['max_hc'] = _fmt(cls_before - WHEEL_LOSS_CLASS_DROP)
            class_paid.append(corner)
            ctx.log.append(f"{owner}: {label} {what} lost from a doubled corner - handling class {_fmt(cls_before)} -> {record['max_hc']}")
        if intact:
            d = 2 if len(on_corner) - len(intact) == 1 else 3
            why = f"{label} {what} lost ({len(intact)} still on that corner)"
            if roll_control:
                lose_handling(record, owner, d, 'hazard', speed, why, ctx)
            else:
                record['hc'] = _fmt(max(STATUS_FLOOR, handling_status(record) - d))
                ctx.event(owner, 'blowout', [], f"{owner}: {why} - handling -{d}")
            continue
        if len(on_corner) <= 1:
            cls_before = handling_class(record)
            drop = WHEEL_LOSS_CLASS_DROP if whole_wheel else TIRE_LOSS_CLASS_DROP
            record['max_hc'] = _fmt(cls_before - drop)
            ctx.log.append(f"{owner}: {label} {what} lost - handling class {_fmt(cls_before)} -> {record['max_hc']}")
        if corner not in lost_corners:
            lost_corners.append(corner)
        why = f"{label} {what} blown out (handling class now {record['max_hc']})"
        if roll_control:
            lose_handling(record, owner, 0, 'hazard', speed, why, ctx, set_to=STATUS_FLOOR)
        else:
            record['hc'] = _fmt(STATUS_FLOOR)
            ctx.event(owner, 'blowout', [], f"{owner}: {why} - handling -6")
        crippled = len(lost_corners) >= 2 or (vk in ('cycle', 'trike') and lost_corners)
        if crippled and not record.get('lost_two_corners'):
            record['lost_two_corners'] = True
            whatv = f"a {vk} that has lost a wheel" if vk != 'car' else "it has lost wheels on two corners"
            ctx.event(owner, 'blowout', [], f"{owner}: {whatv} - it can no longer steer, accelerate or brake, "
                                            f"and slows 30 mph a turn - roll on Crash Table 1")
            crash(record, owner, 1, speed, ctx)
    record['lost_tires'] = lost
    record['lost_wheels'] = lost_wheels
    record['corner_class_loss'] = class_paid
    record['lost_corners'] = lost_corners


def destroyed_tires(before_tires, state):
    """Ids of tires that had damage points before and have none now."""
    was = {t['id']: t['dp'] for t in before_tires or []}
    return [t['id'] for t in state.get('tires') or [] if t['dp'] <= 0 and was.get(t['id'], 0) > 0]


def hazard_for_gunfire(points):
    """Enemy fire: 1-5 hits D1, 6-9 D2, 10 or more D3 (linked weapons are totalled first); 0 hits is no hazard."""
    p = int(points or 0)
    return 0 if p <= 0 else 1 if p <= 5 else 2 if p <= 9 else 3


# ───────────────────────────────────────── one car, through its snapshot file ─────────────────────────────────────────
def next_control_id(file_data):
    return 1 + sum(len(r.get('dice') or []) for r in file_data if r.get('ControlRecord') == 'ControlRecord')


def apply_speed_delta(file_data, owner, delta):
    """Takes speed lost in a crash off the car's newest CarPosition (towards 0) and off its MovementQueue entry."""
    if not delta:
        return None
    car = next((r for r in reversed(file_data) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == owner), None)
    if car is None:
        return None
    v = int(float(car.get('current_speed', 0) or 0))
    new = max(0, abs(v) + delta) * (1 if v >= 0 else -1)
    car['current_speed'] = new
    mq = next((r for r in reversed(file_data) if r.get('MovementQueue') == 'MovementQueue'), None)
    for p in (mq or {}).get('players', []):
        if p.get('username') == owner:
            p['speed'] = new
    return v, new


def handling_event(snapshot_path, owner, d, source, speed, why, file_data, phase_file, rng=None, travel_heading=None, crash_extra=0):
    """One maneuver or hazard for one car: lowers its handling, makes the control roll (and any crash), and writes the snapshot.
    The dice go into a ControlRecord in file_data. Returns the record (None if the snapshot cannot be read or nothing happened)."""
    if not snapshot_path or d <= 0:
        return None
    record, wrapped = read_snapshot(snapshot_path)
    if record is None:
        return None
    ctx = Ctx(phase_file, next_control_id(file_data), rng)
    ctx.travel_heading = travel_heading
    lost = lose_handling(record, owner, d, source, speed, why, ctx, crash_extra=crash_extra)
    write_snapshot(snapshot_path, record, wrapped)
    return finish(file_data, owner, ctx, why, lost)


def blowout_event(snapshot_path, owner, tire_ids, speed, file_data, phase_file, rng=None, whole_wheel=False, why='tire destroyed'):
    """Tires already destroyed by damage (a shot at a tire, a cycle's wheel): the blowout rules (tire_blowouts), recorded as a
    ControlRecord. Returns the record, or None."""
    if not snapshot_path or not tire_ids:
        return None
    record, wrapped = read_snapshot(snapshot_path)
    if record is None:
        return None
    ctx = Ctx(phase_file, next_control_id(file_data), rng)
    lost = tire_blowouts(record, owner, list(tire_ids), speed, ctx, whole_wheel=whole_wheel)
    write_snapshot(snapshot_path, record, wrapped)
    return finish(file_data, owner, ctx, why, lost)


def phase_difficulty(record, phase):
    """The D of the maneuvers and hazards this car has had in `phase` ('T1P3'): taken off its own aimed fire in that phase."""
    tally = record.get('phase_difficulty') or {}
    return float(tally.get('d', 0)) if tally.get('phase') == phase else 0.0


def finish(file_data, owner, ctx, why, lost):
    """Applies a run's speed loss to the phase file and records it (a ControlRecord with its dice)."""
    change = apply_speed_delta(file_data, owner, ctx.speed_delta)
    for line in ctx.log:
        print(f"[HANDLING] {line}")
    if change:
        print(f"[HANDLING] {owner}: speed {change[0]} -> {change[1]} mph from the crash")
    rec = {'ControlRecord': 'ControlRecord', 'owner': owner, 'why': why, 'lost_control': bool(lost),
           'log': ctx.log, 'speed_change': list(change) if change else None, 'dice': ctx.events}
    file_data.append(rec)
    return rec


# ───────────────────────────────────────── end of turn ─────────────────────────────────────────
def recover_handling(record):
    """End of turn: the handling status rises by the handling class (at least 1), never above the class. Returns (before, after)."""
    cls = handling_class(record)
    before = handling_status(record)
    after = min(cls, before + max(1.0, cls))
    if after < before:                    # the class fell below the status (a lost tire): the status comes down to it
        after = cls
    record['hc'] = _fmt(after)
    return before, after


# ───────────────────────────────────────── reflexes, at the start of the game ─────────────────────────────────────────
def driver_skill(record):
    """The driver's Driver skill bonus from the design's crew rows (the first crew member drives); 0 if none is listed."""
    for i in range(12):
        title = record.get(f'self.crew_title_{i}')
        if title is None:
            break
        if str(title).strip().lower() == 'driver':
            return int(_num(record.get(f'self.crew_skill_driver_{i}'), 0))
    return int(_num(record.get('self.crew_skill_driver_0'), 0))


def effective_driver_skill(record):
    """The Driver skill of whoever is at the wheel (vehicle.driver), -2 if wounded; 0 if nobody able is driving."""
    if not ((record.get('damage_state') or {}).get('crew')):
        return driver_skill(record)                   # nothing has been hit yet: the design's Driver
    d = vehicle.driver(record)
    if not d or not vehicle.can_act(d):
        return 0
    try:
        idx = int(str(d['id']).split('-')[1]) - 1
    except (IndexError, ValueError):
        idx = 0
    skill = int(_num(record.get(f'self.crew_skill_driver_{idx}'), 0))
    return max(0, skill + vehicle.skill_penalty(d)) if skill else 0


def maneuver_extra_difficulty(record):
    """Extra difficulty on every maneuver: a substitute driver at the wheel (D2, rulebook p.42)."""
    return 2 if record.get('substitute_driver') else 0


SUBSTITUTE_TITLES = ('gunner', 'passenger', 'co-driver', 'codriver')


def crew_status(record, owner, speed, ctx):
    """After crew damage: notes each crew member's new condition (wounded / unconscious / dead) and, once the driver can no longer
    drive (rulebook p.42): the reflex bonus to handling class is lost; a cycle goes to Crash Table 1 at +4; any other vehicle is taken
    over by a front-seat gunner or passenger who can act (every maneuver +D2, and he cannot also fire in a turn he steers), or else
    runs on uncontrolled - straight ahead, slowing 5 mph a turn ('uncontrolled')."""
    state = _state(record)
    seen = record.get('crew_conditions') or {}
    for c in state.get('crew') or []:
        cond = vehicle.crew_condition(c)
        if seen.get(c['id'], vehicle.CREW_OK) != cond:
            ctx.event(owner, 'crew', [], f"{owner}: {c.get('title', 'crew')} ({c['id']}) is {cond.upper()}"
                      + (' - skills at -2' if cond == vehicle.WOUNDED else ''))
            ctx.log.append(f"{owner}: {c['id']} {seen.get(c['id'], 'ok')} -> {cond}")
        seen[c['id']] = cond
    record['crew_conditions'] = seen
    drv = vehicle.driver(record)
    if drv is None or vehicle.can_act(drv):
        return
    if not record.get('reflex_lost'):
        bonus = int((record.get('reflex_roll') or {}).get('bonus', 0) or 0)
        record['reflex_lost'] = True
        if bonus:
            cls = handling_class(record)
            record['max_hc'] = _fmt(cls - bonus)
            record['hc'] = _fmt(min(handling_status(record), cls - bonus))
            ctx.log.append(f"{owner}: driver out - reflex bonus lost, handling class {_fmt(cls)} -> {record['max_hc']}")
    if vehicle.kind(record) == 'cycle':
        if not record.get('uncontrolled'):
            record['uncontrolled'] = True
            ctx.event(owner, 'crew', [], f"{owner}: the rider is {vehicle.status_word(drv)} - the cycle goes to Crash Table 1 at +4")
            crash(record, owner, 1, speed, ctx, extra=4)
        return
    sub = next((c for c in state.get('crew') or [] if c is not drv and vehicle.can_act(c)
                and any(t in str(c.get('title', '')).lower() for t in SUBSTITUTE_TITLES)), None)
    if sub:
        record['substitute_driver'] = sub['id']
        record.pop('uncontrolled', None)
        ctx.event(owner, 'crew', [], f"{owner}: the driver is {vehicle.status_word(drv)} - {sub.get('title')} ({sub['id']}) takes the wheel "
                                    f"(every maneuver +D2; no firing in a turn he steers)")
    elif not record.get('uncontrolled'):
        record['uncontrolled'] = True
        record.pop('substitute_driver', None)
        ctx.event(owner, 'crew', [], f"{owner}: the driver is {vehicle.status_word(drv)} and nobody can take the wheel - "
                                    f"the car runs on straight ahead, slowing 5 mph a turn")


def crew_status_event(snapshot_path, owner, speed, file_data, phase_file, rng=None):
    """crew_status for one car, through its snapshot; the events go into a ControlRecord. Returns the record or None."""
    record, wrapped = read_snapshot(snapshot_path) if snapshot_path else (None, False)
    if record is None:
        return None
    ctx = Ctx(phase_file, next_control_id(file_data), rng)
    crew_status(record, owner, speed, ctx)
    write_snapshot(snapshot_path, record, wrapped)
    if not ctx.events and not ctx.log:
        return None
    return finish(file_data, owner, ctx, 'crew hit', False)


def reflex_bonus(total):
    """Reflex roll (1d6 + driver skill): 5 -> handling class +1, 6 or more -> +2, else nothing."""
    return 2 if total >= 6 else 1 if total == 5 else 0


def roll_reflexes(record, owner, rng=None):
    """Once per game: rolls the driver's reflexes and raises the handling class (and the status, which starts at the class) by the
    bonus. Returns a dice event (without its id), or None if this car has already rolled."""
    if record.get('reflex_roll'):
        return None
    rng = rng or _damage.RNG or random.SystemRandom()
    roll = rng.randint(1, 6)
    skill = driver_skill(record)
    total = roll + skill
    bonus = reflex_bonus(total)
    base = handling_class(record)
    status = handling_status(record)
    record['max_hc'] = _fmt(base + bonus)
    record['hc'] = _fmt(min(base + bonus, status + bonus))     # the status starts at the class (and rises with it)
    record['reflex_roll'] = {'roll': roll, 'skill': skill, 'total': total, 'bonus': bonus, 'base_hc': _fmt(base)}
    caption = (f"{owner} reflex roll: {roll}" + (f" + driver skill {skill}" if skill else '') + f" = {total} - "
               + (f"handling class +{bonus}: {_fmt(base)} -> {record['max_hc']}" if bonus else f"no bonus, handling class stays {_fmt(base)}"))
    return {'kind': 'reflex', 'between': [owner], 'expression': '1d6', 'count': 1, 'modifier': skill, 'rolls': [roll],
            'total': total, 'damage': 0, 'caption': caption, 'bonus': bonus}


# ───────────────────────────────────────── braking, at the start of the turn ─────────────────────────────────────────
BRAKING_DIFFICULTY = {15: 1, 20: 2, 25: 3, 30: 5, 35: 7, 40: 9, 45: 11}      # mph of deceleration -> D (up to 10 mph is free)
BRAKING_TIRE_DAMAGE = {35: (0, 2), 40: (1, 0), 45: (1, 3)}                   # -> (dice, plus) for EACH tire


def braking_event(snapshot_path, owner, decel, speed, file_data, phase_file, rng=None):
    """Deceleration of more than 10 mph is a maneuver (rulebook p.8): -15 D1, -20 D2, -25 D3, -30 D5, -35 D7, -40 D9, -45 D11, with
    a control roll at `speed` (the speed the car was braking from; a lost roll goes to Crash Table 1). From -35 on each tire also
    takes damage (2, 1d, 1d+3), rolled per tire; a tire that goes to 0 is a blowout. The dice go into a ControlRecord.
    Returns the record, or None if braking this hard is no maneuver or the snapshot cannot be read."""
    decel = abs(int(decel))
    d = BRAKING_DIFFICULTY.get(decel, 0 if decel <= 10 else 11 + 2 * ((decel - 45 + 4) // 5))
    if not snapshot_path or d <= 0:
        return None
    record, wrapped = read_snapshot(snapshot_path)
    if record is None:
        return None
    ctx = Ctx(phase_file, next_control_id(file_data), rng)
    why = f"braking -{decel} mph"
    lost = lose_handling(record, owner, d, 'maneuver', speed, why, ctx, crash_extra=-(-decel // 20))   # +1 per 20 mph (or part)
    dice, plus = BRAKING_TIRE_DAMAGE.get(decel, (1, 3) if decel > 45 else (0, 0))
    if dice or plus:
        state = _state(record)
        before = [dict(t) for t in state.get('tires') or []]
        rolls, parts = [], []
        for t in state.get('tires') or []:
            if t['dp'] <= 0:
                continue
            r = [ctx.rng.randint(1, 6) for _ in range(dice)]
            rolls += r
            dmg = sum(r) + plus
            t['dp'] = max(0, t['dp'] - dmg)
            parts.append(f"{t['id'].replace('_', ' ')} {dmg}" + (' DESTROYED' if t['dp'] == 0 else ''))
        expr = f"{dice}d+{plus}" if dice and plus else (f"{dice}d" if dice else str(plus))
        ctx.event(owner, 'braking', rolls, f"{owner} brakes hard (-{decel} mph): each tire takes {expr}: " + (', '.join(parts) or 'no tires left'),
                  expression=f"{len(rolls)}d6", modifier=plus * len(parts))
        ctx.log.append(f"{owner}: braking tire damage {', '.join(parts)}")
        blown = destroyed_tires(before, state)
        if blown:
            tire_blowouts(record, owner, blown, speed, ctx)
    write_snapshot(snapshot_path, record, wrapped)
    return finish(file_data, owner, ctx, why, lost)

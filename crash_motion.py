"""
crash_motion.py - moving a car on a crash (rulebook pp.14-16).

handling.crash() does not move the car: it stores each Crash Table result that moves the car in the snapshot's 'pending_crash'
list, with the phase it happened in ('T1P3'), the way the car was going ('travel_heading', compass degrees; None = its facing)
and, where the rules say to roll for it, the direction already rolled ('dir': +1 clockwise / -1 counter-clockwise).
"The result of a Crash Table roll is applied at the beginning of the next phase in which a vehicle moves", so a result is due on
the car's first move in a LATER phase than the one it was rolled in. Then:

    fishtail   the back swings 1, 2 or 3 squares (1/4" each; 15 degrees each on the turning key) about the opposite front
               corner, and the car then makes the move its driver chose
    skid       the car slides 1/4" to 1" the way it was going, keeping its facing, and moves straight ahead for the rest of the
               move (a half move: at most 1/2" of skid). A moderate or severe skid leaves a trivial or minor skid for its next phase
    spinout    each move: a 90 degree turn (the same way every time) while it slides 1" the way it was going (a half move:
               45 degrees and 1/2"). Before each move after the first the driver tries to recover: a control roll at handling -6
    roll       the first move turns it sideways while it slides 1"; every move after that it slides 1". Each move it rolls a
               quarter turn and takes 1d on the side it lands on (side, top, other side, bottom: then each tire takes 1d,
               or the bottom once the tires are gone)
    vault      it flies 1d inches the way it was going, lands on its top (an odd number of inches: two sides a inch) or its
               bottom and takes collision damage at the speed it crashed at on that side, every occupant takes 1 point
               (body armor does not help), and it goes on rolling
Fishtails from one move are added together (at most 3 squares); of the other results only the worst is used ("he only suffers
the worst result rolled"), and a car skids at most once a phase. A spinout or roll goes on ('crash_motion') until the car stops:
it slows 20 mph a turn (forced_speed_change). A car that has lost tires on two corners can no longer steer, accelerate or brake
and slows 30 mph a turn.

Simplifications: the car's travel direction after a recovered spinout is simply its facing (no forced T-stop); a vaulting car
is checked against walls and cars along its whole flight; a roll does not flip end over end after a tight bend.
"""
import random

import damage as _damage
from damage import apply_collision, build_damage_state, has_ramplate, ram_roll
from handling import STATUS_FLOOR, control_cell

SQUARE_DEG = 15                       # one 1/4" square of fishtail
MAX_FISHTAIL_SQUARES = 3
SEVERITY = {'skid': 0, 'bootleg': 5, 'spinout': 10, 'roll': 20, 'vault': 30}      # skids rank by their length (10-40 px) below these
SPINOUT_DECEL = 20
TWO_CORNER_DECEL = 30
UNCONTROLLED_DECEL = 5                # the driver is out and nobody took the wheel (rulebook p.42)


def phase_tuple(key):
    """'T1P3' (or 'T1P3M.txt') -> (1, 3); anything else -> (0, 0)."""
    s = str(key or '').split('.')[0]
    if s[-1:] in ('M', 'C'):
        s = s[:-1]
    try:
        t, p = s[1:].split('P')
        return int(t), int(p)
    except (ValueError, IndexError):
        return 0, 0


def due(record, phase_now):
    """The pending crash results that take effect on a move in phase_now (rolled in an earlier phase)."""
    now = phase_tuple(phase_now)
    return [e for e in record.get('pending_crash') or [] if isinstance(e, dict) and e.get('kind') and phase_tuple(e.get('phase')) < now]


def _worst(entries):
    best = None
    for e in entries:
        if e.get('kind') == 'fishtail':
            continue
        score = SEVERITY.get(e['kind'], 0) + (int(e.get('px', 0)) / 10 if e['kind'] == 'skid' else 0)
        if best is None or score > best[0]:
            best = (score, e)
    return best[1] if best else None


def movement_restriction(record, phase_now):
    """None, or why this car may only move straight ahead this phase (the page greys out every other maneuver button)."""
    if not record:
        return None
    if record.get('wrecked'):
        return record['wrecked']
    if record.get('air'):
        return 'in the air: it flies straight on until it lands'
    motion = record.get('crash_motion') or {}
    worst = _worst(due(record, phase_now))
    if worst is not None:
        if worst.get('controlled'):
            return 'finishing a controlled skid'
        if worst['kind'] == 'bootleg':
            return 'finishing a bootlegger reverse'
        return {'skid': 'skidding', 'spinout': 'spinning out', 'roll': 'rolling', 'vault': 'vaulting'}[worst['kind']] + ' (Crash Table result)'
    if motion.get('kind') == 'tstop':
        return 'T-stopping: it skids sideways until it stops'
    if motion.get('kind') == 'spinout':
        return 'spinning out'
    if motion.get('kind') == 'roll':
        return 'rolling'
    if record.get('lost_two_corners'):
        return 'wheels lost: it cannot steer'
    if record.get('uncontrolled'):
        return 'nobody able is driving: it runs on straight ahead'
    if record.get('substitute_driver') and int(record.get('sub_fired_turn') or -1) == phase_tuple(phase_now)[0]:
        return 'the substitute driver has fired this turn: he cannot steer as well'
    return None


def forced_speed_change(record, current_speed):
    """(change, why) when the car may not choose its speed this turn, else None."""
    cur = abs(int(float(current_speed or 0)))
    if record.get('wrecked'):
        return -cur, record['wrecked']
    decel, why = 0, []
    if record.get('air'):
        why.append('in the air: no speed change until after it lands')
    if (record.get('crash_motion') or {}).get('kind') in ('spinout', 'roll'):
        decel, why = SPINOUT_DECEL, [f"{record['crash_motion']['kind'].replace('roll', 'rolling').replace('spinout', 'spinning out')}: slows {SPINOUT_DECEL} mph a turn"]
    if (record.get('crash_motion') or {}).get('kind') == 'tstop':
        why.append('T-stopping: it slows 20 mph for every inch it skids')
    if record.get('lost_two_corners'):
        decel = max(decel, TWO_CORNER_DECEL)
        why.append(f"wheels lost: cannot accelerate or brake, slows {TWO_CORNER_DECEL} mph a turn")
    if record.get('uncontrolled'):
        decel = max(decel, UNCONTROLLED_DECEL)
        why.append(f"nobody able is driving: slows {UNCONTROLLED_DECEL} mph a turn")
    import fire
    engine = fire.forced_decel(record, cur)
    if engine and engine[0] > decel:
        decel = engine[0]
        why.append(engine[1])
    if not why:
        return None
    return -min(cur, decel), '; '.join(why)


def plan(record, maneuver, start_h, phase_now, half=None):
    """The path this move really takes (a collision.maneuver_pose spec) and what it uses up. No dice: the same answer for the
    preview and the move. Returns {'spec', 'forced', 'kind', 'entries', 'notes', 'travel', 'dir', 'fishtail'};
    'forced' is True when the driver's maneuver is replaced (the car goes straight wherever it goes)."""
    record = record or {}
    move_px = 20.0 if (half if half is not None else str(maneuver).upper() == 'HALF') else 40.0
    entries = due(record, phase_now)
    out = {'spec': maneuver, 'forced': False, 'kind': None, 'entries': entries, 'notes': [], 'travel': None, 'dir': None, 'fishtail': 0}
    segs = []

    fish = [e for e in entries if e.get('kind') == 'fishtail']
    if fish:
        squares = min(MAX_FISHTAIL_SQUARES, sum(int(e.get('squares', 1)) for e in fish))
        d = int(fish[0].get('dir') or 1)
        segs.append(f"FISH:{d * SQUARE_DEG * squares}")
        out['fishtail'] = squares
        out['dir'] = d
        out['notes'].append(f"fishtails {squares} square{'s' if squares > 1 else ''}, the back swinging " + ('left' if d > 0 else 'right'))

    worst = _worst(entries)
    motion = record.get('crash_motion') or {}
    if motion.get('kind') and worst is not None and SEVERITY.get(motion['kind'], 0) > SEVERITY.get(worst['kind'], 0) + (int(worst.get('px', 0)) / 10 if worst['kind'] == 'skid' else 0):
        worst = None                              # already rolling (or spinning): a lesser new result does not add to it
    elif worst is not None and worst['kind'] in ('spinout', 'roll', 'vault'):
        motion = {}                               # the new result replaces what was going on

    def travel_of(src):
        t = src.get('travel_heading')
        return float(start_h if t is None else t) % 360

    if worst is not None:
        kind = worst['kind']
        travel = travel_of(worst)
        out.update(kind=kind, forced=True, travel=travel)
        if kind == 'skid':
            a = min(float(worst.get('px', 10)), move_px)
            segs.append(f"SKID:{a:g}:{travel:g}")
            if move_px - a > 0:
                segs.append(f"FWD:{move_px - a:g}")
            out['notes'].append(f"skids {a / 40:g}\" the way it was going, then straight ahead")
        elif kind == 'spinout':
            d = int(worst.get('dir') or out['dir'] or 1)
            out['dir'] = d
            segs.append(f"SPIN:{d * (90 if move_px >= 40 else 45)}:{move_px:g}:{travel:g}")
            out['notes'].append(f"spins out: turns {'clockwise' if d > 0 else 'counter-clockwise'} sliding {move_px / 40:g}\"")
        elif kind == 'roll':
            d = int(worst.get('dir') or 1)
            out['dir'] = d
            segs.append(f"SPIN:{d * 90}:{move_px:g}:{travel:g}")
            out['notes'].append(f"turns sideways and rolls, sliding {move_px / 40:g}\"")
        elif kind == 'bootleg':                   # the second half of a bootlegger reverse: round the rest of the way, then stop
            d = int(worst.get('dir') or 1)
            out['dir'] = d
            segs.append(f"SPIN:{d * 90}:{move_px / 2:g}:{travel:g}")
            out['notes'].append('completes the bootlegger reverse and stops, facing the way it came')
        else:                                     # vault
            inches = int(worst.get('inches') or 1)
            out['dir'] = int(worst.get('dir') or 1)
            segs.append(f"SKID:{inches * 40}:{travel:g}")
            out['notes'].append(f"vaults {inches}\" through the air")
    elif motion.get('kind') == 'tstop':
        travel = travel_of(motion)
        out.update(kind='tstop', forced=True, travel=travel)
        segs.append(f"SKID:{move_px:g}:{travel:g}")
        out['notes'].append(f"T-stop: skids sideways {move_px / 40:g}\"")
    elif motion.get('kind') in ('spinout', 'roll'):
        travel = travel_of(motion)
        d = int(motion.get('dir') or 1)
        out.update(kind=motion['kind'], forced=True, travel=travel, dir=d)
        if motion['kind'] == 'spinout':
            segs.append(f"SPIN:{d * (90 if move_px >= 40 else 45)}:{move_px:g}:{travel:g}")
            out['notes'].append(f"still spinning: turns {'clockwise' if d > 0 else 'counter-clockwise'} sliding {move_px / 40:g}\"")
        else:
            segs.append(f"SKID:{move_px:g}:{travel:g}")
            out['notes'].append(f"still rolling: slides {move_px / 40:g}\"")
    if not out['forced']:
        segs.append(str(maneuver))
    out['spec'] = '|'.join(segs)
    return out


def try_spin_recovery(record, speed, rng, owner=''):
    """A spinning car's driver tries to regain control before the move: a control roll at handling -6. Returns a dice event
    (without its id) or None when the car is not spinning. Success ends the spinout."""
    motion = record.get('crash_motion') or {}
    if motion.get('kind') != 'spinout':
        return None
    cell = control_cell(speed, STATUS_FLOOR)
    if cell == 'safe':
        record.pop('crash_motion', None)
        return {'kind': 'recovery', 'rolls': [], 'caption': f"{owner} regains control from the spinout (safe at {int(speed)} mph)"}
    if cell == 'XX':
        return {'kind': 'recovery', 'rolls': [], 'caption': f"{owner} cannot recover from the spinout at {int(speed)} mph (XX at handling -6)"}
    roll = rng.randint(1, 6)
    ok = roll >= int(cell)
    if ok:
        record.pop('crash_motion', None)
    return {'kind': 'recovery', 'rolls': [roll], 'caption': f"{owner} tries to recover from the spinout: control at handling -6 needs {cell}+, "
                                                           f"rolled {roll} - " + ('REGAINS CONTROL' if ok else 'still spinning')}


def _state(record):
    state = record.get('damage_state') or build_damage_state(record)
    if 'ramplate' not in state:
        state['ramplate'] = {'working': True} if has_ramplate(record) else None
    record['damage_state'] = state
    return state


ROLL_SIDES = ('underbody', 'lead', 'top', 'trail')       # quarter 1 lands on the leading side, 2 the top, 3 the other side, 4 the bottom


def _roll_quarter(record, state, motion, rng, owner):
    """One quarter roll: 1d on the side it lands on (the bottom: 1d to each tire, or to the bottom once they are gone)."""
    motion['quarter'] = int(motion.get('quarter', 0)) + 1
    lands = ROLL_SIDES[motion['quarter'] % 4]
    d = int(motion.get('dir') or 1)
    side = {'lead': 'left' if d > 0 else 'right', 'trail': 'right' if d > 0 else 'left'}.get(lands, lands)
    events, reports = [], []
    tires = [t for t in state.get('tires') or [] if t['dp'] > 0]
    if lands == 'underbody' and tires:
        rolls = []
        for t in tires:
            r = rng.randint(1, 6)
            rolls.append(r)
            t['dp'] = max(0, t['dp'] - r)
        events.append({'kind': 'roll', 'rolls': rolls,
                       'caption': f"{owner} rolls back onto its wheels: each tire takes 1d (" + ', '.join(f"{t['id'].replace('_', ' ')} {r}" for t, r in zip(tires, rolls)) + ')'})
    else:
        r = rng.randint(1, 6)
        rep = apply_collision(state, side, r)
        reports.append(dict(rep, owner=owner, points=r, why='rolling'))
        events.append({'kind': 'roll', 'rolls': [r], 'damage': r, 'caption': f"{owner} rolls onto its {side}: {r} damage to the {side}"})
    record['upright'] = lands == 'underbody'
    return events, reports


def commit(record, the_plan, owner, phase_now, rng=None, speed_at_start=0):
    """Applies what the planned move used up and did: clears the results it used, leaves the follow-up skid of a moderate or
    severe skid for the next phase, starts or carries on a spinout or roll, and rolls the damage of rolling and landing.
    Returns (dice events without ids, damage reports, log lines). The caller writes the snapshot."""
    rng = rng or _damage.RNG or random.SystemRandom()
    used = the_plan.get('entries') or []
    if used:
        ids = {id(e) for e in used}
        record['pending_crash'] = [e for e in record.get('pending_crash') or [] if id(e) not in ids and e not in used]
    events, reports, log = [], [], list(the_plan.get('notes') or [])
    kind = the_plan.get('kind')
    worst = _worst(used)
    if worst is not None and worst.get('kind') == 'skid' and int(worst.get('next_px') or 0) > 0:
        nxt = int(worst['next_px'])
        record.setdefault('pending_crash', []).append({'turn': phase_tuple(phase_now)[0], 'phase': phase_tuple_key(phase_now), 'table': 1,
                                                       'result': 'trivial skid' if nxt <= 10 else 'minor skid', 'kind': 'skid', 'px': nxt,
                                                       'next_px': 0, 'travel_heading': None, 'effect': f'skids {nxt / 40:g}" on its next move'})
        log.append(f"a {'trivial' if nxt <= 10 else 'minor'} skid follows on its next phase")
    state = _state(record)
    new = worst is not None and worst.get('kind') == kind and kind in ('spinout', 'roll', 'vault')
    if kind == 'spinout' and new:
        record['crash_motion'] = {'kind': 'spinout', 'dir': the_plan.get('dir') or 1, 'travel_heading': the_plan.get('travel'), 'since': phase_tuple_key(phase_now)}
    elif kind == 'roll':
        motion = record.get('crash_motion') if not new else None
        if not motion or motion.get('kind') != 'roll':
            motion = {'kind': 'roll', 'dir': the_plan.get('dir') or 1, 'travel_heading': the_plan.get('travel'), 'quarter': 0, 'since': phase_tuple_key(phase_now)}
        record['crash_motion'] = motion
        ev, rep = _roll_quarter(record, state, motion, rng, owner)
        events += ev
        reports += rep
    elif kind == 'vault' and new:
        inches = int(worst.get('inches') or 1)
        lands = 'top' if inches % 2 else 'underbody'
        speed = int(worst.get('speed') or speed_at_start or 0)
        roll = ram_roll(speed, rng)
        rep = apply_collision(state, lands, roll['damage'])
        reports.append(dict(rep, owner=owner, points=roll['damage'], why='vault landing'))
        events.append({'kind': 'vault', 'rolls': roll['rolls'], 'damage': roll['damage'], 'modifier': roll['modifier'], 'expression': roll['expression'],
                       'caption': f"{owner} lands on its {lands} after a {inches}\" vault: collision damage at {speed} mph ({roll['expression']}) = {roll['damage']}"})
        hurt = []
        for c in state.get('crew') or []:
            if c['dp'] > 0 and not c.get('outside'):
                c['dp'] -= 1
                hurt.append(c['title'])
        if hurt:
            events.append({'kind': 'vault', 'rolls': [], 'caption': f"{owner}: every occupant takes 1 point on landing ({', '.join(hurt)})"})
        record['crash_motion'] = {'kind': 'roll', 'dir': the_plan.get('dir') or 1, 'travel_heading': the_plan.get('travel'),
                                  'quarter': 2 if lands == 'top' else 0, 'since': phase_tuple_key(phase_now)}
        record['upright'] = lands == 'underbody'
    record['damage_state'] = state
    return events, reports, log


def phase_tuple_key(phase_now):
    t, p = phase_tuple(phase_now)
    return f"T{t}P{p}"


def stop_if_halted(record, new_speed):
    """A spinout or roll ends when the car comes to a halt. A car that stops rolling may be driven again only if it is right side
    up with tires on at least three corners. Returns a line for the log, or None."""
    motion = record.get('crash_motion') or {}
    if not motion or int(new_speed or 0) > 0:
        return None
    record.pop('crash_motion', None)
    if motion.get('kind') == 'tstop':
        return 'the T-stop ends: the car has come to a halt'
    if motion.get('kind') == 'roll':
        tires_left = sum(1 for t in (_state(record).get('tires') or []) if t['dp'] > 0)
        if record.get('upright') is False or tires_left < 3:
            record['wrecked'] = 'wrecked: it stopped rolling ' + ('upside down or on its side' if record.get('upright') is False else f'with tires on only {tires_left} corners')
            return record['wrecked']
        return 'stopped rolling, right side up'
    return 'the spinout stops: the car has come to a halt'

"""
damage_io.py - keeps each player's live damage state inside their design snapshot file
(games/<game id>/player_<position>_<design>), next to the design it was built from.

The snapshot is one Python literal, either a dict or a list holding one dict; the layout is preserved on write.
The state is built from the design the first time a car is hit and kept under the key 'damage_state'.
"""
import ast
import os

import damage as _damage
from damage import apply_collision, apply_gunfire, build_damage_state, has_ramplate
from debris import add_to_phase_tally, phase_key


def read_snapshot(path):
    """-> (record dict, wrapped_in_list). (None, False) when the file is missing or cannot be read."""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            raw = f.read().strip()
        parsed = ast.literal_eval(raw) if raw else None
    except (OSError, ValueError, SyntaxError):
        return None, False
    if isinstance(parsed, dict):
        return parsed, False
    if isinstance(parsed, list) and parsed and isinstance(parsed[0], dict):
        return parsed[0], True
    return None, False


def write_snapshot(path, record, wrapped):
    with open(path, 'w', encoding='utf-8') as f:
        f.write((str([record]) if wrapped else str(record)) + '\n')


def _weight(record):
    try:
        return float(str(record.get('total_weight', 0)).strip())
    except (TypeError, ValueError):
        return 0.0


def apply_damage_orders(paths, orders, phase_file=None, file_data=None):
    """Applies damage orders ({'owner', 'side', 'points', 'why'}; gunfire orders add 'source': 'gunfire' and 'natural_sixes') to the owners' snapshots.
    paths: {username: snapshot path}. Returns one report per order; a car with no readable snapshot is skipped.
    phase_file (e.g. 'T1P3M.txt'): adds each report to the car's damage total for the phase (debris.add_to_phase_tally), and the
    report's 'drops' says whether it threw a debris counter and/or an obstacle (see debris.py); its 'weight' is the car's weight."""
    if isinstance(orders, tuple):
        raise TypeError("apply_damage_orders needs the list of orders but was given (orders, rolls): collision_damage_orders now returns "
                        "both, so handle_game_confirm_move must be the current version, which does  orders, dice_events = collision_damage_orders(...)")
    loaded, reports = {}, []
    for o in orders:
        owner = o['owner']
        if owner not in loaded:
            path = paths.get(owner)
            record, wrapped = read_snapshot(path) if path and os.path.exists(path) else (None, False)
            if record is None:
                loaded[owner] = None
            else:
                state = record.get('damage_state') or build_damage_state(record)
                if 'ramplate' not in state:                     # a state saved before ramplates were tracked
                    state['ramplate'] = {'working': _damage.front_armor_allocated(record)} if has_ramplate(record) else None
                if 'aero' not in state:                         # a state saved before wheelguards, hubs and spoilers were tracked
                    _damage.add_accessories(state, record)
                record['damage_state'] = state
                loaded[owner] = (path, record, wrapped, state)
        entry = loaded[owner]
        if entry is None:
            reports.append({'owner': owner, 'side': o['side'], 'points': o['points'], 'why': o['why'], 'roll': o.get('roll'), 'skipped': 'no snapshot for this player'})
            continue
        if o.get('source') == 'gunfire' and o.get('target'):          # an aimed shot: hit location (tires, turret, cycles, trikes)
            import vehicle as _vehicle
            rep = _damage.apply_gunfire_at(entry[3], o['side'], o['points'], natural_sixes=o.get('natural_sixes', 0), rng=_damage.RNG,
                                           target=o['target'], vkind=_vehicle.kind(entry[1]), reversed_trike=_vehicle.is_reversed_trike(entry[1]))
        elif o.get('source') == 'gunfire':
            rep = apply_gunfire(entry[3], o['side'], o['points'], natural_sixes=o.get('natural_sixes', 0), rng=_damage.RNG)
        else:
            rep = apply_collision(entry[3], o['side'], o['points'])
        _damage.check_aero(entry[3], rep['side'], o['points'])             # a spoiler or airdam goes with its side's armor
        reports.append({'owner': owner, 'side': rep['side'], 'points': o['points'], 'why': o['why'], 'roll': o.get('roll'), 'source': rep['source'], 'went_internal': rep['went_internal'],
                        'lost': rep['lost'], 'passed_through': rep.get('passed_through', 0), 'exit_side': rep.get('exit_side'),
                        'absorbed': rep.get('absorbed', 0), 'metal_lost': rep.get('metal_lost', 0), 'at_pose': o.get('at_pose'),
                        'changes': rep['changes'], 'destroyed': rep['destroyed'],
                        'location': rep.get('location'), 'location_rolls': rep.get('location_rolls') or []})
        if phase_file:
            reports[-1]['drops'] = add_to_phase_tally(entry[3], phase_key(phase_file), rep)
            reports[-1]['weight'] = _weight(entry[1])
        # fire risks for the end of the turn, and the gas engine's critical damage roll (fire.py)
        try:
            import fire as _fire
            turn = int(str(phase_file or 'T0').split('P')[0][1:] or 0) if str(phase_file or '').startswith('T') else 0
            fev = _fire.note_damage(entry[1], rep, turn, source=o.get('source') or 'collision', weapon=o.get('why', ''))
            if fev:
                reports[-1]['fire_events'] = [dict(e, between=[owner]) for e in fev]
        except Exception as fire_err:                               # fire is extra: never lose the damage over it
            print(f"[FIRE ERROR] {fire_err}")
    for entry in loaded.values():
        if entry is not None:
            write_snapshot(entry[0], entry[1], entry[2])
    if file_data is not None and phase_file:
        record_side_events(file_data, phase_file, [e for r in reports for e in r.get('fire_events') or []], 'damage effects')
    return reports


def record_side_events(file_data, phase_file, events, why, owner=None):
    """Dice events (without ids) that follow from damage - engine criticals, fuel leaks, fire - as a ControlRecord in the phase file,
    so every page animates them. Ids continue the phase file's K numbers."""
    if not events:
        return None
    base = str(phase_file).rsplit('.', 1)[0]
    n = 1 + sum(len(r.get('dice') or []) for r in file_data if r.get('ControlRecord') == 'ControlRecord')
    dice = []
    for ev in events:
        rolls = ev.get('rolls') or []
        dice.append(dict({'between': [owner] if owner else ev.get('between', []), 'expression': f"{len(rolls)}d6", 'count': len(rolls),
                          'modifier': 0, 'total': sum(rolls), 'damage': 0}, **ev, id=f"{base}-K{n + len(dice)}"))
    for d in dice:
        print(f"[DICE] {d['id']}: {d['caption']}")
    rec = {'ControlRecord': 'ControlRecord', 'owner': owner or (dice[0]['between'] or [''])[0], 'why': why, 'lost_control': False,
           'log': [d['caption'] for d in dice], 'speed_change': None, 'dice': dice}
    file_data.append(rec)
    return rec

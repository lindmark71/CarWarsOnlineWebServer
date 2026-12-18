"""
vehicle.py - what kind of vehicle a design is, and the facts about it the rules keep asking (rulebook pp.39, 41-42, 67-76).

Pure rules on the player snapshot (the saved design dict plus the live keys the server adds); no file access.

    kind(record)              'cycle', 'trike' or 'car' (vans, pickups, campers and station wagons count as cars)
    size_modifiers(record, arc)   the target-size to-hit modifiers, for a shot from the target's 'Front', 'Back' or 'Side' arc
    corner_of(tire_id)        the wheel position a tire is on: a six-wheeler's middle tires share the back corners (p.19)
    is_gas(record)            a gas (internal combustion) engine rather than an electric power plant
    extinguisher(record)      'IFE', 'FE', 'PFE' or None
    crew_condition(member)    'ok', 'wounded', 'unconscious' or 'dead' (3 DP: wounded by the first hit, out by the second, dead by the third)
    driver(record)            the crew member at the wheel (the Driver, or a substitute who took over)
"""
import re

CREW_OK, WOUNDED, UNCONSCIOUS, DEAD = 'ok', 'wounded', 'unconscious', 'dead'


def _num(value, default=0.0):
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return float(default)


def body(record):
    return str((record or {}).get('self.selected_body') or '').strip()


def wheel_count(record):
    return int(_num(record.get('self.var_front_tire_qty'))) + int(_num(record.get('self.var_rear_tire_qty')))


def kind(record):
    b = body(record).lower()
    if 'cycle' in b or wheel_count(record) == 2:
        return 'cycle'
    if 'trike' in b or wheel_count(record) == 3:
        return 'trike'
    return 'car'


def is_reversed_trike(record):
    return kind(record) == 'trike' and bool(re.search(r'\brev', body(record).lower()))


def trike_size(record):
    b = body(record).lower()
    if re.search(r'x-?\s*h|extra', b):
        return 'x-heavy'
    if 'heavy' in b or 'hvy' in b:
        return 'heavy'
    if 'medium' in b or 'med' in b:
        return 'medium'
    return 'light'


TRIKE_SIZE_MODS = {'light': (-3, -2), 'medium': (-2, -1), 'heavy': (-1, -1), 'x-heavy': (-1, 0)}     # (front/back, side)


def size_modifiers(record, firer_arcs):
    """Target-size to-hit modifiers (p.39) for a shot at this vehicle. firer_arcs: the set of the target's arcs the firer is in
    ('Front', 'Back', 'Side'); a firer on an arc boundary gets the worse (defender's favour). Returns [(why, modifier)]."""
    arcs = set(firer_arcs or ()) or {'Side'}
    end_on = bool(arcs & {'Front', 'Back'})
    k = kind(record)
    out = []
    if k == 'cycle':
        out.append(('cycle target, from its front or back' if end_on else 'cycle target, from the side', -3 if end_on else -2))
    elif k == 'trike':
        fb, side = TRIKE_SIZE_MODS[trike_size(record)]
        worst = min(([fb] if end_on else []) + ([side] if 'Side' in arcs else []))
        if worst:
            out.append((f"{trike_size(record)} trike target", worst))
    else:
        if end_on:
            out.append(('car hit from its front or rear', -1))
        if re.search(r'compact', body(record).lower()):
            out.append((f"{body(record).lower()} target", -1))
    return out


# ───────────────────────────────────────── wheels ─────────────────────────────────────────
def corner_of(tire_id):
    """The wheel position of a tire: a six-wheeler's middle tires share the back corners; cycles have 'front' and 'back'."""
    t = str(tire_id)
    if t.startswith('middle_'):
        return 'back_' + t.split('_', 1)[1]
    return t


def corners(state):
    """{corner: [tire dicts]} for a damage state."""
    out = {}
    for t in (state or {}).get('tires') or []:
        out.setdefault(corner_of(t['id']), []).append(t)
    return out


# ───────────────────────────────────────── power plant and equipment ─────────────────────────────────────────
def is_gas(record):
    e = str(record.get('self.selected_engine') or '').lower()
    return 'cid' in e or ' ic ' in f" {e} " or 'gas engine' in e


def accessories(record):
    """[(name, qty)] of the design's accessories."""
    out = []
    for i in range(60):
        name = record.get(f'self.selected_accessory_{i}')
        if name is None and i > 20:
            break
        if name:
            out.append((str(name), int(_num(record.get(f'self.accessory_{i}_qty'), 1))))
    return out


def accessory_qty(record, pattern):
    rx = re.compile(pattern, re.I)
    return sum(q for n, q in accessories(record) if rx.search(n))


def extinguisher(record):
    names = ' | '.join(n for n, _ in accessories(record)).lower()
    if 'improved fe' in names or '(ife)' in names or 'improved fire' in names:
        return 'IFE'
    if 'portable fire' in names or '(pfe)' in names:
        return 'PFE'
    if 'fire extinguisher' in names or '(fe)' in names:
        return 'FE'
    return None


def has_fireproof_armor(record):
    return 'fireproof' in str(record.get('self.selected_outer_armor') or '').lower() or 'fp ' in str(record.get('self.selected_outer_armor') or '').lower()


def spoiler_airdam_count(record):
    return accessory_qty(record, r'spoiler|airdam')


def top_speed(record):
    return _num(record.get('top_speed'), 0)


def has_htm(record):
    """High-torque motors (an electric power plant only): the design lists 'High Torque Motors (HTM)' or 'HTMs, Heavy Duty'."""
    if 'electric' not in str(record.get('self.selected_engine') or '').lower():
        return False
    for k in range(40):
        name = str(record.get(f'self.selected_accessory_{k}') or '').lower()
        if ('torque' in name or re.search(r'\bhd?htms?\b', name)) and _num(record.get(f'self.accessory_{k}_qty'), 1) > 0:
            return True
    return False


HTM_ACCEL = 5                 # engaged: +5 mph acceleration ...
HTM_TOP_SPEED = 0.75          # ... and the top speed cut by 1/4 (the designer's note on the accessory)


def reverse_top_speed(record):
    """Reverse: up to 1/5 of the top speed, rounded down (to a 5 mph step); a cycle cannot reverse (it is pushed at 2.5 mph)."""
    if kind(record) == 'cycle':
        return 0
    return int(top_speed(record) / 5 // 5 * 5)


# ───────────────────────────────────────── crew ─────────────────────────────────────────
def crew_condition(member):
    dp = int(_num((member or {}).get('dp'), 3))
    mx = int(_num((member or {}).get('max'), 3))
    if dp <= 0:
        return DEAD
    if dp <= mx - 2:
        return UNCONSCIOUS
    if dp < mx:
        return WOUNDED
    return CREW_OK


def can_act(member):
    """Able to act inside the vehicle: not unconscious or dead, and not out of it on foot (pedestrians.py)."""
    return not (member or {}).get('outside') and crew_condition(member) in (CREW_OK, WOUNDED)


def status_word(member):
    """crew_condition, or 'on foot outside the vehicle' for a crew member who has got out."""
    return 'on foot outside the vehicle' if (member or {}).get('outside') else crew_condition(member)


def skill_penalty(member):
    """A wounded crew member's skills are at -2."""
    return -2 if crew_condition(member) == WOUNDED else 0


def crew_state_member(record, crew_id):
    """The damage-state crew entry for a firing-dialog crew id ('crew_0') or a state id ('crew-1')."""
    state = (record or {}).get('damage_state') or {}
    cid = str(crew_id or '')
    m = re.match(r'^crew_(\d+)$', cid)
    sid = f"crew-{int(m.group(1)) + 1}" if m else cid
    return next((c for c in state.get('crew') or [] if c['id'] == sid), None)


def driver(record):
    """The damage-state crew entry at the wheel: a substitute driver once one has taken over, else the Driver (else the first crew)."""
    state = (record or {}).get('damage_state') or {}
    crew = state.get('crew') or []
    sub = record.get('substitute_driver')
    if sub:
        m = next((c for c in crew if c['id'] == sub), None)
        if m:
            return m
    return next((c for c in crew if str(c.get('title', '')).strip().lower() == 'driver'), crew[0] if crew else None)


# ───────────────────────────────────────── ammunition ─────────────────────────────────────────
NO_AMMO_WEAPONS = re.compile(r'laser', re.I)          # lasers draw on the power plant: no shots to count


def _weapon_groups(record):
    for g in range(40):
        name = record.get(f'self.selected_sub_weapon_{g}_canvas')
        qty = int(_num(record.get(f'self.var_sub_weapon_{g}_qty')))
        if name and qty > 0:
            yield g, str(name), qty


def ammo_family(name):
    """The launcher a load of ammunition fits: 'Spear 1000 MD - Spider Mine' -> 'spear 1000 md'."""
    return str(name or '').split(' - ')[0].strip().lower()


def extra_loads(record):
    """Mixed ammunition (e.g. spider mines in a Spear 1000): a design row with qty 0 is not a weapon but more ammunition for a
    launcher of the same family - one with the same facing, else any. {launcher row: [(load name, shots), ...]}; rows with no
    launcher are left out."""
    launchers = [(g, name, str(record.get(f'self.weapon_armor_facing_{g}', '')).lower()) for g, name, _ in _weapon_groups(record)]
    out = {}
    for g in range(40):
        name = record.get(f'self.selected_sub_weapon_{g}_canvas')
        qty = int(_num(record.get(f'self.var_sub_weapon_{g}_qty')))
        shots = int(_num(record.get(f'self.var_sub_weapon_ammo_{g}_qty'), 0))
        if not name or qty > 0 or shots <= 0:
            continue
        fam, facing = ammo_family(name), str(record.get(f'self.weapon_armor_facing_{g}', '')).lower()
        same = [lg for lg, ln, lf in launchers if ammo_family(ln) == fam]
        home = next((lg for lg, ln, lf in launchers if ammo_family(ln) == fam and lf == facing), same[0] if same else None)
        if home is not None:
            out.setdefault(home, []).append((str(name), shots))
    return out


def ammo_table(record):
    """The live ammunition, kept in the damage state: {state weapon id ('weapon-1-1'): {'shots', 'mags', 'per_mag'}};
    a weapon with no shots to count (lasers) is not listed. Built from the design the first time it is asked for.
    A launcher with mixed ammunition (extra_loads) also has 'loads': [{'name', 'shots', 'full'}] (its own load first) and
    'loaded': the load the next shot uses; 'shots' is then the total. The extra loads go to the first launcher of a row."""
    state = record.get('damage_state')
    if not isinstance(state, dict):
        from damage import build_damage_state
        state = record['damage_state'] = build_damage_state(record)
    if isinstance(state.get('ammo'), dict):
        return state['ammo']
    table = {}
    extras = extra_loads(record)
    for g, name, qty in _weapon_groups(record):
        if NO_AMMO_WEAPONS.search(name):
            continue
        shots = int(_num(record.get(f'self.var_sub_weapon_ammo_{g}_qty'), 0))
        mags = int(_num(record.get(f'self.var_sub_weapon_extra_mags_{g}_qty'), 0))
        for n in range(1, qty + 1):
            entry = {'shots': shots, 'mags': mags, 'per_mag': shots, 'name': name}
            if n == 1 and extras.get(g):
                loads = [{'name': name, 'shots': shots, 'full': shots}] + [{'name': ln, 'shots': s, 'full': s} for ln, s in extras[g]]
                entry.update(loads=loads, loaded=next((l['name'] for l in loads if l['shots'] > 0), name),
                             shots=sum(l['shots'] for l in loads))
            table[f'weapon-{g + 1}-{n}'] = entry
    state['ammo'] = table
    return table


def _load_for_next_shot(entry):
    loads = entry.get('loads') or []
    chosen = next((l for l in loads if l['name'] == entry.get('loaded') and l['shots'] > 0), None)
    return chosen or next((l for l in loads if l['shots'] > 0), None)


def next_load(record, weapon_id):
    """The ammunition the weapon's next shot uses: the chosen load (or the next one with shots left); its own name when not mixed."""
    entry = ammo_table(record).get(weapon_id)
    if not entry:
        return None
    load = _load_for_next_shot(entry)
    return load['name'] if load else entry.get('name')


def select_load(record, weapon_id, load_name):
    """Chooses which load a launcher with mixed ammunition fires next. True if it has that load with shots left."""
    entry = ammo_table(record).get(weapon_id)
    if not entry or not any(l['name'] == load_name and l['shots'] > 0 for l in entry.get('loads') or []):
        return False
    entry['loaded'] = load_name
    return True


def ammo_left(record, weapon_id):
    """Shots left in the weapon (None: not counted - unlimited)."""
    entry = ammo_table(record).get(weapon_id)
    return None if entry is None else int(entry['shots'])


def use_shot(record, weapon_id, n=1):
    """Uses n shots. Returns the name of the load used (mixed ammunition), else the weapon's own name (None if not counted)."""
    entry = ammo_table(record).get(weapon_id)
    if entry is None:
        return None
    used = entry.get('name')
    if entry.get('loads'):
        for _ in range(n):
            load = _load_for_next_shot(entry)
            if not load:
                break
            load['shots'] -= 1
            used = load['name']
        entry['shots'] = sum(l['shots'] for l in entry['loads'])
        if entry.get('loaded') and not any(l['name'] == entry['loaded'] and l['shots'] > 0 for l in entry['loads']):
            entry['loaded'] = next((l['name'] for l in entry['loads'] if l['shots'] > 0), entry['loaded'])
        return used
    entry['shots'] = max(0, int(entry['shots']) - n)
    return used


def reload(record, weapon_id):
    """Swaps in an extra magazine: True if there was one."""
    entry = ammo_table(record).get(weapon_id)
    if not entry or int(entry.get('mags', 0)) <= 0:
        return False
    entry['mags'] = int(entry['mags']) - 1
    if entry.get('loads'):                             # a spare magazine for a mixed launcher: each load back to what it started with
        for l in entry['loads']:
            l['shots'] = int(l.get('full', 0))
        entry['shots'] = sum(l['shots'] for l in entry['loads'])
        return True
    entry['shots'] = int(entry.get('per_mag', 0))
    return True


def power_plant_out(record):
    eng = ((record or {}).get('damage_state') or {}).get('engine')
    return bool(eng) and int(eng.get('dp', 1)) <= 0


def is_laser(name):
    return bool(NO_AMMO_WEAPONS.search(str(name or '')))


# ───────────────────────────────────────── called shots (rulebook p.38) ─────────────────────────────────────────
def damage_state(record):
    """The car's damage state, built from the design the first time it is needed."""
    if not record.get('damage_state'):
        from damage import build_damage_state
        record['damage_state'] = build_damage_state(record)
    return record['damage_state']


def tire_visible(tire_id, side):
    """Whether a tire can be aimed at from the shooter's side of the target: a corner's tire from either of its two sides,
    a middle tire from its own side, a cycle's or trike's single front/back wheel from that end or either side."""
    tid = str(tire_id)
    if tid in ('front', 'back'):
        return side in (tid, 'left', 'right')
    parts = tid.split('_')
    if parts[0] == 'middle':
        return side == parts[-1]
    return side in parts


def target_parts(record, side):
    """The parts of this vehicle that can be aimed at by a shooter on its `side` (front/back/left/right):
    [{'id', 'label', 'modifier'}]. 'body' (the vehicle itself, no extra penalty), each visible tire -3, a turret -2 (any side),
    a trike's top -2 (not from behind), a cycle's rider -3 (from the side only)."""
    vk = kind(record)
    state = damage_state(record)
    out = [{'id': 'body', 'label': 'Vehicle', 'modifier': 0}]
    for t in state.get('tires') or []:
        if t['dp'] > 0 and tire_visible(t['id'], side):
            out.append({'id': f"tire:{t['id']}", 'label': f"{t['id'].replace('_', ' ').title()} tire", 'modifier': -3})
    turret = [w for w in state.get('weapons') or [] if w['side'] == 'top' and w['dp'] > 0]
    if turret:
        out.append({'id': 'turret', 'label': 'Turret', 'modifier': -2})
    if vk == 'trike' and side != 'back' and not turret:
        out.append({'id': 'top', 'label': 'Top', 'modifier': -2})
    if vk == 'cycle' and side in ('left', 'right'):
        out.append({'id': 'rider', 'label': 'Rider', 'modifier': -3})
    return out

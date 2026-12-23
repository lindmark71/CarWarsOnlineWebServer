"""
damage.py - armor, components and crew damage for Car Wars Online.

Pure rules: no file or database access. The live state is plain dicts and lists, so it can be written
straight into a player's snapshot file.

    state  = build_damage_state(design)                      # from a saved design (the player snapshot)
    report = apply_gunfire(state, 'left', damage, natural_sixes=1)
    report = apply_collision(state, 'front', damage)

Damage on a side goes through the OUTER armor, then the INNER armor, and what is left goes INTERNAL.

  Plastic armor       ablative, gunfire or collision: every point of damage removes a point.
  Metal vs gunfire    absorbs up to its current strength without losing any; the rest passes through.
                      Separately, after the damage has been allocated, every natural 6 on the damage
                      dice takes one point off the sheet (METAL_SIX_LOSS), whether or not damage passed.
  Metal vs collision  absorbs up to 3 x its current strength; beyond that the rest passes through. Every
                      collision also wears it: 1 point per 3 points absorbed (or part of 3), but no more than
                      half of what it has left, rounded up (10 hit by 3 -> 9; 9 hit by 27 -> 4; 1 hit by 1 -> 0).

Internal damage depends on the source:
  gunfire             one weapon on that side (chosen at random) takes all it can; whatever is left skips
                      the other weapons and goes inside (with no weapon left on that side it goes straight inside):
    left/right (and top/underbody)   ONE internal component (engine, gas tank or crew area) chosen at random.
    front/back        EACH internal component in line, one at a time (see _in_line_order).
                      Either way, what is still left passes through to the opposite side (below).
  collision, front/back   one item at a time until it is destroyed or the damage is used up:
                      the weapons on that facing, then the internal components in line (see _in_line_order).
  in line             from the FRONT: engine (power plant), crew, gas tank. From the BACK: gas tank, crew, engine.
  collision, side (and top/underbody)   the weapons on that side share the damage evenly until they are
                      all destroyed; then the engine, the crew area and the gas tank share what is left evenly.
  passing through     (gunfire and collision) what the internal components cannot absorb carries on to the OPPOSITE
                      side and hits its armor from the inside: the INNER armor, then the OUTER armor. Beyond that it
                      is lost. Natural 6s wear only the armor the shot came in through.

Component armor (on a side's weapons, the power plant, the gas tank or crew) is used up before what it covers, for both sources.
Crew have CREW_BASE_DP each. Component armor around crew is used up first, for both sources. Personal armor comes
next and wears away like plastic: body armor (3 dp) and improved body armor (6 dp) protect against gunfire only;
impact armor (6 dp) protects against collisions and gunfire. Against gunfire a crew member's body armor takes the
hit first and the impact armor next.
A component with 0 dp is destroyed and damage beyond that is lost. A crew member at 0 dp is dead.

Ramplate (always on the front; state['ramplate'] = {'working': bool}, None without one). Checked after every hit:
  front armor all plastic        destroyed when the front plastic is all gone (every front layer at 0).
  any metal in the front armor   destroyed when a metal front layer is down to half its strength or less.
  no front armor at all          already destroyed: with no front armor allocated it never works, even before the game begins.
While it works, a collision on its front adds 2 per die to the other car's damage and takes 1 per die off its own (a 1 stays 1);
against a wall only the second part applies. The collision that destroys it still counts it.
"""
import copy
import math
import random
import re

SIDES = ('front', 'back', 'left', 'right', 'top', 'underbody')
SIDE_ALIASES = {'front': 'front', 'back': 'back', 'rear': 'back', 'left': 'left', 'right': 'right',
                'top': 'top', 'turret': 'top', 'underbody': 'underbody', 'under': 'underbody'}
CREW_BASE_DP = 3
PERSONAL_ARMOR = {                    # personal equipment (pe_selection_N): name in lower case -> (what it protects against, dp)
    'body armor': ('gunfire', 3),
    'body armor, improved': ('gunfire', 6),
    'impact armor': ('collision', 6),
}
IMPACT_ARMOR_COVERS_GUNFIRE = True    # impact armor protects against collisions AND gunfire (body armor: gunfire only)
METAL_SIX_LOSS = 1             # points a metal sheet loses for each natural 6 on the damage dice (gunfire only)
METAL_COLLISION_MULT = 3       # a metal sheet takes this many times its strength from a collision before letting damage through


# ───────────────────────────────────────── building the state ─────────────────────────────────────────
def _int(v, default=0):
    try:
        return int(float(str(v).strip()))
    except (TypeError, ValueError):
        return default


def armor_kind(name):
    """'metal' or 'plastic' from an armor's name ('MET Outer Armor', 'Normal Plastic Inner Armor'); unknown types are ablative."""
    n = (name or '').lower()
    if 'plastic' in n:
        return 'plastic'
    if re.search(r'\bmet(al)?\b', n):
        return 'metal'
    return 'plastic'


def _tires(d):
    """Each tire carries the non-zero tire dp: a design may leave the front or the rear dp at 0 and still have four tires."""
    front_qty, rear_qty = _int(d.get('self.var_front_tire_qty')), _int(d.get('self.var_rear_tire_qty'))
    front_dp, rear_dp = _int(d.get('front_tire_dp')), _int(d.get('rear_tire_dp'))
    count = front_qty + rear_qty
    if count == 2:                                                       # a cycle
        positions = ['front', 'back']
    elif count == 3:                                                     # a trike
        positions = ['front', 'back_left', 'back_right'] if front_qty <= 1 else ['front_left', 'front_right', 'back']
    elif count in (4, 6):
        positions = ['front_left', 'front_right', 'back_left', 'back_right', 'middle_left', 'middle_right'][:count]
    else:
        positions = [f'tire_{n}' for n in range(1, max(0, count) + 1)]
    tires = []
    for pos in positions:
        dp = (front_dp or rear_dp) if pos.startswith('front') else (rear_dp or front_dp)
        tires.append({'id': pos, 'dp': dp, 'max': dp})
    return tires


def build_damage_state(design):
    """The live damage state for a design (the saved design dict, as it is stored in the player snapshot)."""
    d = design
    notes = []
    state = {'version': 1, 'armor': {}, 'weapons': [], 'engine': None, 'gas_tank': None, 'crew': [],
             'component_armor': [], 'tires': _tires(d), 'notes': notes,
             'ramplate': {'working': True} if has_ramplate(d) else None}
    add_accessories(state, d)

    outer_kind, inner_kind = armor_kind(d.get('self.selected_outer_armor')), armor_kind(d.get('self.selected_inner_armor'))
    for side in SIDES:
        o = _int(d.get(f'self.var_outer_{side}_armor_allocation_qty'))
        i = _int(d.get(f'self.var_inner_{side}_armor_allocation_qty'))
        state['armor'][side] = {'outer': {'kind': outer_kind, 'dp': o, 'max': o}, 'inner': {'kind': inner_kind, 'dp': i, 'max': i}}

    for g in range(40):                                                   # weapon groups: each of `qty` weapons has the group's dp
        name = d.get(f'self.selected_sub_weapon_{g}_canvas')
        qty = _int(d.get(f'self.var_sub_weapon_{g}_qty'))
        if not name or qty <= 0:
            continue
        raw_side = str(d.get(f'self.weapon_armor_facing_{g}', 'front')).strip().lower()
        side = SIDE_ALIASES.get(raw_side)
        if side is None:
            notes.append(f"weapon group {g} ({name}): unknown facing {raw_side!r}, placed on the top")
            side = 'top'
        dp = _int(d.get(f'self.label_hidden_sub_weapon_{g}_dp'))
        for n in range(1, qty + 1):
            state['weapons'].append({'id': f'weapon-{g + 1}-{n}', 'name': name, 'side': side, 'dp': dp, 'max': dp})

    if _int(d.get('engine_dp')) > 0:
        state['engine'] = {'dp': _int(d.get('engine_dp')), 'max': _int(d.get('engine_dp'))}
    if _int(d.get('gas_tank_dp')) > 0:
        state['gas_tank'] = {'dp': _int(d.get('gas_tank_dp')), 'max': _int(d.get('gas_tank_dp'))}

    for c in range(12):
        title = d.get(f'self.crew_title_{c}')
        if title:
            state['crew'].append({'id': f'crew-{c + 1}', 'title': str(title), 'dp': CREW_BASE_DP, 'max': CREW_BASE_DP, 'body_armor': 0, 'impact_armor': 0})
    if not state['crew']:                                                 # some designs (a cycle) list nobody; every vehicle has a driver
        notes.append('no crew listed in the design: assumed one Driver')
        state['crew'].append({'id': 'crew-1', 'title': 'Driver', 'dp': CREW_BASE_DP, 'max': CREW_BASE_DP, 'body_armor': 0, 'impact_armor': 0})

    body_units, impact_units = [], []                                     # personal armor: the design lists items and quantities, not who wears them
    for k in range(30):
        item = PERSONAL_ARMOR.get(str(d.get(f'self.pe_selection_{k}') or '').strip().lower())
        if item:
            against, points = item
            (body_units if against == 'gunfire' else impact_units).extend([points] * max(0, _int(d.get(f'self.pe_qty_{k}'), 1)))
    for units, field, label in ((sorted(body_units, reverse=True), 'body_armor', 'body armor'), (sorted(impact_units, reverse=True), 'impact_armor', 'impact armor')):
        for crew, points in zip(state['crew'], units):                    # the best goes to the first crew member (the driver)
            crew[field] = points
        if len(units) > len(state['crew']):
            notes.append(f"{len(units) - len(state['crew'])} {label} item(s) with no crew member left to wear them")

    for k in range(20):                                                   # component armor: around the weapons on a side, the power plant, the gas tank or crew
        kind_name, points = d.get(f'self.ca_type_{k}'), _int(d.get(f'self.ca_count_qty_{k}'))
        if not kind_name or points <= 0:
            continue
        facing = str(d.get(f'self.ca_facing_{k}', '')).strip().lower()
        side = SIDE_ALIASES.get(facing)
        if side:
            covers = [w['id'] for w in state['weapons'] if w['side'] == side]
            what = f'no weapon on the {side}'
        elif facing in ('power plant', 'engine'):
            covers, what = (['engine'] if state['engine'] else []), 'no power plant'
        elif facing == 'gas tank':
            covers, what = (['gas_tank'] if state['gas_tank'] else []), 'no gas tank'
        else:
            wants_both = 'both' in facing or ('driver' in facing and 'gunner' in facing)
            covers = [c['id'] for c in state['crew'] if c['title'].lower() in facing or (wants_both and c['title'].lower() in ('driver', 'gunner'))]
            what = 'no crew member matches'
        if not covers:
            notes.append(f"component armor {k} ({facing!r}): {what}, ignored")
            continue
        pool = {'id': f'ca-{k + 1}', 'kind': armor_kind(kind_name), 'dp': points, 'max': points, 'covers': covers}
        if side:
            pool['side'] = side
        state['component_armor'].append(pool)
    if state['ramplate'] and not front_armor_allocated(d):
        state['ramplate']['working'] = False
        notes.append('ramplate with no front armor: destroyed from the start')
    return state


# ───────────────────────────────────────── the rules ─────────────────────────────────────────
def _armor_absorb(layer, damage, source, sixes=0):
    """One sheet of armor takes a hit. Returns (absorbed, passed_through); changes layer['dp']."""
    dp = layer['dp']
    if damage <= 0 or dp <= 0:
        return 0, max(0, damage)
    if layer['kind'] == 'metal':
        if source == 'collision':
            absorbed = min(damage, METAL_COLLISION_MULT * dp)         # takes up to 3 x its strength before letting anything through ...
            worn = -(-absorbed // METAL_COLLISION_MULT)               # ... and every collision wears it: 1 point per 3 absorbed (or part of 3),
            layer['dp'] = dp - min(worn, (dp + 1) // 2)               # up to half of what is left, rounded up
            return absorbed, damage - absorbed
        absorbed = min(dp, damage)                                    # gunfire: absorbs up to its strength, loses nothing by it ...
        layer['dp'] = max(0, dp - METAL_SIX_LOSS * max(0, sixes))     # ... but each natural 6 then takes a point, whether or not damage passed
        return absorbed, damage - absorbed
    absorbed = min(dp, damage)                                        # plastic is ablative
    layer['dp'] -= absorbed
    return absorbed, damage - absorbed


def _hit_armor(state, side, damage, source, sixes, layers=('outer', 'inner')):
    """Damage through a side's armor, in the order given: ('outer', 'inner') coming in, ('inner', 'outer') going out."""
    for name in layers:
        _, damage = _armor_absorb(state['armor'][side][name], damage, source, sixes)
    return damage


OPPOSITE_SIDE = {'front': 'back', 'back': 'front', 'left': 'right', 'right': 'left', 'top': 'underbody', 'underbody': 'top'}


def _weapons_on(state, side):
    return [w for w in state['weapons'] if w['side'] == side and w['dp'] > 0]


def _alive_crew(state):
    return [c for c in state['crew'] if c['dp'] > 0 and not c.get('outside')]     # a crew member on foot is not in the car


def _hit_crew(state, crew, damage, source, sixes=0):
    """Component armor first, then the personal armor that applies to this source, then the crew member. Returns (taken, left_over)."""
    taken = 0
    for pool in state['component_armor']:
        if crew['id'] in pool['covers'] and pool['dp'] > 0 and damage > 0:
            a, damage = _armor_absorb(pool, damage, source, sixes)
            taken += a
    worn = ['body_armor'] + (['impact_armor'] if IMPACT_ARMOR_COVERS_GUNFIRE else []) if source == 'gunfire' else ['impact_armor']
    for field in worn:
        if crew.get(field, 0) > 0 and damage > 0:
            a = min(crew[field], damage)
            crew[field] -= a
            damage -= a
            taken += a
    if damage > 0 and crew['dp'] > 0:
        a = min(crew['dp'], damage)
        crew['dp'] -= a
        damage -= a
        taken += a
    return taken, damage


def _hit_item(state, item, item_id, damage, source, sixes=0):
    """A weapon, the power plant or the gas tank takes a hit: any component armor around it first, then the item.
    Returns (taken, left_over). Armor around an item that is already destroyed no longer stops anything."""
    taken = 0
    if item['dp'] > 0:
        for pool in state['component_armor']:
            if item_id in pool['covers'] and pool['dp'] > 0 and damage > 0:
                a, damage = _armor_absorb(pool, damage, source, sixes)
                taken += a
    a = _take(item, max(0, damage))
    return taken + a, damage - a


def _hit_part(state, part, damage, source, sixes=0):
    """The engine or the gas tank ('engine' / 'gas_tank'), with its component armor. Returns what is left over."""
    if not state[part]:
        return damage
    return _hit_item(state, state[part], part, damage, source, sixes)[1]


def _spread(items, damage, absorb, alive):
    """Shares damage evenly among the items still alive, re-sharing what the destroyed ones cannot take. Returns what is left."""
    while damage > 0:
        live = [it for it in items if alive(it)]
        if not live:
            break
        base, extra = divmod(damage, len(live))
        progressed = 0
        for idx, it in enumerate(live):
            share = base + (1 if idx < extra else 0)
            if share > 0:
                taken = absorb(it, share)
                progressed += taken
                damage -= taken
        if progressed == 0:
            break
    return damage


def _take(item, amount):
    a = min(item['dp'], amount)
    item['dp'] -= a
    return a


def _internal_targets(state):
    t = []
    if state['engine'] and state['engine']['dp'] > 0:
        t.append('engine')
    if _alive_crew(state):
        t.append('crew')
    if state['gas_tank'] and state['gas_tank']['dp'] > 0:
        t.append('gas_tank')
    return t


def _internal_gunfire(state, side, damage, sixes, rng):
    weapons = _weapons_on(state, side)
    if weapons and damage > 0:
        w = rng.choice(weapons)                                       # one weapon (with its component armor) takes all it can ...
        damage = _hit_item(state, w, w['id'], damage, 'gunfire', sixes)[1]
        if damage <= 0:
            return 0                                                  # ... and if it survives, that is all
    if damage <= 0:
        return 0
    if side in ('front', 'back'):                                     # front to back: every internal component in line
        return _internal_gunfire_in_line(state, side, damage, sixes)
    targets = _internal_targets(state)                                # side to side: the rest skips the other weapons, one component inside
    if not targets:
        return damage
    pick = rng.choice(targets)
    if pick in ('engine', 'gas_tank'):
        return _hit_part(state, pick, damage, 'gunfire', sixes)
    return _hit_crew(state, rng.choice(_alive_crew(state)), damage, 'gunfire', sixes)[1]


def _in_line_order(side):
    """The internal components met in line: from the front engine, crew, gas tank; from the back the reverse."""
    return ('gas_tank', 'crew', 'engine') if side == 'back' else ('engine', 'crew', 'gas_tank')


def _internal_in_line(state, side, damage, source, sixes=0):
    """Past the weapons, front or back: each internal component in turn (_in_line_order) takes all it can."""
    for part in _in_line_order(side):
        if damage <= 0:
            break
        if part == 'crew':
            for c in _alive_crew(state):
                if damage > 0:
                    damage = _hit_crew(state, c, damage, source, sixes)[1]
        elif state[part]:
            damage = _hit_part(state, part, damage, source, sixes)
    return damage


def _internal_gunfire_in_line(state, side, damage, sixes):
    """Gunfire from the front or back, past the weapons."""
    return _internal_in_line(state, side, damage, 'gunfire', sixes)


def _internal_collision_in_line(state, side, damage):
    """Front or back: one item at a time - the weapons on that facing, then the internal components in line."""
    for w in _weapons_on(state, side):
        damage = _hit_item(state, w, w['id'], damage, 'collision')[1]
    return _internal_in_line(state, side, damage, 'collision')


def _crew_area_absorb(state, share):
    left = _spread(_alive_crew(state), share, lambda c, s: _hit_crew(state, c, s, 'collision')[0], lambda c: c['dp'] > 0)
    return share - left


def _internal_collision_shared(state, side, damage):
    """Sides (and top/underbody): the weapons on that side share it until all are destroyed, then the engine, crew area and gas tank share it."""
    damage = _spread(_weapons_on(state, side), damage, lambda w, s: _hit_item(state, w, w['id'], s, 'collision')[0], lambda w: w['dp'] > 0)
    if damage > 0 and not _weapons_on(state, side):
        parts = _internal_targets(state)

        def absorb(part, share):
            if part == 'crew':
                return _crew_area_absorb(state, share)
            return _hit_item(state, state[part], part, share, 'collision')[0]
        damage = _spread(parts, damage, absorb, lambda part: part in _internal_targets(state))
    return damage


# ───────────────────────────────────────── what to call ─────────────────────────────────────────
def _snapshot(state):
    out = {}
    for side in SIDES:
        for layer in ('outer', 'inner'):
            out[f'{side} {layer} armor'] = state['armor'][side][layer]['dp']
    for w in state['weapons']:
        out[f"{w['side']} {w['name']} ({w['id']})"] = w['dp']
    for name in ('engine', 'gas_tank'):
        if state[name]:
            out[name.replace('_', ' ')] = state[name]['dp']
    for c in state['crew']:
        out[f"{c['title']} ({c['id']})"] = c['dp']
        out[f"{c['title']} body armor"] = c.get('body_armor', 0)
        out[f"{c['title']} impact armor"] = c.get('impact_armor', 0)
    for p in state['component_armor']:
        out[f"component armor ({p['id']})"] = p['dp']
    for t in state.get('tires') or []:
        out[f"tire {t['id']}"] = t['dp']
    if state.get('ramplate'):
        out['ramplate'] = 1 if state['ramplate'].get('working') else 0
    for tid, g in (state.get('wheelguards') or {}).items():
        out[f"wheelguard {tid}"] = g['dp']
    for tid, h in (state.get('hubs') or {}).items():
        out[f"hub {tid}"] = h['dp']
    for part, a in (state.get('aero') or {}).items():
        out[part] = 1 if a.get('working') else 0
    return out


# ───────────────────────────────────────── wheelguards, hubs, spoilers and airdams ─────────────────────────────────────────
GUARD_POINTS_MAX = 10        # a wheelguard or hub weighs at most 40 lbs (10 points of plastic at 4 lbs a point)
GUARD_STOPS = 4              # a tire targeted and hit: 1d, 1-4 the wheelguard takes it (rulebook p.66) ...
CYCLE_GUARD_STOPS = 5        # ... a cycle's wheelguard 1-5 ...
HUB_STOPS = 4                # ... an armored hub 1-4, and only from the side
AERO_PLASTIC_ON_METAL = 30   # plastic spoiler/airdam on a metal-armored car: gone after 30 points to that side


def _accessories(design):
    for k in range(40):
        name = str(design.get(f'self.selected_accessory_{k}') or '')
        qty = _int(design.get(f'self.accessory_{k}_qty'), 1)
        if name and qty > 0:
            yield name, name.lower(), qty


def _share(points, ids):
    """Points shared out over the tire ids (the first ones get any remainder), each at most GUARD_POINTS_MAX."""
    out = {}
    for n, tid in enumerate(ids):
        p = min(GUARD_POINTS_MAX, points // len(ids) + (1 if n < points % len(ids) else 0))
        if p > 0:
            out[tid] = p
    return out


def add_accessories(state, design):
    """Wheelguards and armored hubs (state['wheelguards'] / state['hubs']: {tire id: {'dp', 'max', 'kind'}}) and spoilers/airdams
    (state['aero']: {'spoiler'|'airdam': {'working', 'side', 'kind', 'taken'}}) from the design's accessories. A design gives the
    points of armor (accessory qty): 'Wheelguards, Rear' go on the back tires, 'Front' on the front ones, otherwise every tire; hubs go on
    the front pair up to 10 points each, then on every outside wheel. 'Spoiler/Airdam' x2 is a spoiler (back) and an airdam (front);
    x1 a spoiler. Fake wheelguards and hubs do nothing."""
    tires = [t['id'] for t in state.get('tires') or []]
    guards, hubs, aero = {}, {}, {}
    cycle = len(tires) == 2
    for name, low, qty in _accessories(design):
        if 'fake' in low:
            continue
        kind = armor_kind(name)
        if 'wheelguard' in low:
            if 'front' in low:
                ids = [t for t in tires if t.startswith('front')]
            elif 'rear' in low or 'back' in low:
                ids = [t for t in tires if not t.startswith('front')]
            else:
                ids = list(tires)
            for tid, p in _share(qty, ids or tires).items():
                guards[tid] = {'dp': p, 'max': p, 'kind': kind, 'stops': CYCLE_GUARD_STOPS if cycle or 'cycle' in low else GUARD_STOPS}
        elif 'hub' in low:
            outside = [t for t in tires if not t.startswith('middle')]
            front = [t for t in outside if t.startswith('front')]
            ids = front if (front and qty <= GUARD_POINTS_MAX * len(front)) else outside
            for tid, p in _share(qty, ids).items():
                hubs[tid] = {'dp': p, 'max': p, 'kind': kind}
        elif 'spoiler' in low or 'airdam' in low:
            parts = (['spoiler', 'airdam'] if qty >= 2 or ('spoiler' in low and 'airdam' in low and qty >= 2) else
                     ['airdam'] if 'spoiler' not in low else ['spoiler'])
            for part in parts:
                aero[part] = {'working': True, 'side': 'back' if part == 'spoiler' else 'front', 'kind': kind, 'taken': 0}
    state['wheelguards'], state['hubs'], state['aero'] = guards, hubs, aero
    return state


def check_aero(state, side, points):
    """A spoiler (back) or airdam (front) is lost with the armor on its side - or, plastic on a metal-armored car, after 30 points
    of damage to that side (rulebook p.70)."""
    for part, a in (state.get('aero') or {}).items():
        if not a.get('working') or a.get('side') != SIDE_ALIASES.get(str(side).lower(), side):
            continue
        a['taken'] = int(a.get('taken', 0)) + max(0, int(points or 0))
        layers = [state['armor'][a['side']][n] for n in ('outer', 'inner') if state['armor'][a['side']][n]['max'] > 0]
        metal_car = any(l['kind'] == 'metal' for l in layers)
        if metal_car and a.get('kind') != 'metal':
            if a['taken'] >= AERO_PLASTIC_ON_METAL:
                a['working'] = False
        elif layers and all(l['dp'] <= 0 for l in layers):
            a['working'] = False


def aero_working(state):
    """('spoiler' working, 'airdam' working)."""
    a = (state or {}).get('aero') or {}
    return bool((a.get('spoiler') or {}).get('working')), bool((a.get('airdam') or {}).get('working'))


def _check_ramplate(state):
    """Destroys the ramplate once the front armor says so (see the top of this file)."""
    rp = state.get('ramplate')
    if not rp or not rp.get('working'):
        return
    layers = [state['armor']['front'][n] for n in ('outer', 'inner') if state['armor']['front'][n]['max'] > 0]
    if not layers:                                                    # no front armor allocated: the ramplate is destroyed already
        rp['working'] = False
        return
    metal = [l for l in layers if l['kind'] == 'metal']
    if metal:
        broken = any(l['dp'] * 2 <= l['max'] for l in metal)         # the metal shell is down to half (or less)
    else:
        broken = all(l['dp'] <= 0 for l in layers)                    # all the plastic is gone
    if broken:
        rp['working'] = False


def ramplate_working(record):
    """Whether a player's car (the snapshot record) still has a working ramplate: its damage state once it has one, else the design."""
    state = record.get('damage_state') if isinstance(record, dict) else None
    if state and 'ramplate' in state:
        return bool(state['ramplate'] and state['ramplate'].get('working'))
    return has_ramplate(record or {}) and front_armor_allocated(record or {})


def front_armor_allocated(design):
    """Whether the design puts any armor on the front (a ramplate on a car with none is destroyed from the start)."""
    return any(_int(design.get(f'self.var_{layer}_front_armor_allocation_qty')) > 0 for layer in ('outer', 'inner'))


def _report(source, side, damage, before_state, state, left_over, went_internal, passed_through=0):
    before, after = _snapshot(before_state), _snapshot(state)
    changes = [{'what': k, 'before': before.get(k, 0), 'after': after[k]} for k in after if after[k] != before.get(k)]
    destroyed = [k for k in after if before.get(k, 0) > 0 and after[k] == 0]
    metal_lost = sum(max(0, before_state['armor'][sd][ly]['dp'] - state['armor'][sd][ly]['dp'])     # debris.py: losing metal armor throws an obstacle
                     for sd in SIDES for ly in ('outer', 'inner') if state['armor'][sd][ly]['kind'] == 'metal')
    return {'source': source, 'side': side, 'damage': damage, 'lost': left_over, 'went_internal': went_internal,
            'absorbed': max(0, damage - left_over), 'metal_lost': metal_lost,
            'passed_through': passed_through, 'exit_side': OPPOSITE_SIDE[side] if passed_through else None,
            'changes': changes, 'destroyed': destroyed}


def apply_gunfire(state, side, damage, natural_sixes=0, rng=None):
    """Gunfire on one side. `damage` is the total; `natural_sixes` is how many damage dice came up 6 (they wear metal armor down)."""
    side = SIDE_ALIASES[side.lower()]
    rng = rng or random
    before = copy.deepcopy(state)
    left = _hit_armor(state, side, max(0, int(damage)), 'gunfire', natural_sixes)
    went_internal = left > 0
    passed_through = 0
    if left > 0:
        left = _internal_gunfire(state, side, left, natural_sixes, rng)
    if left > 0:                                                      # through the car and out the other side, from the inside
        passed_through = left
        left = _hit_armor(state, OPPOSITE_SIDE[side], left, 'gunfire', 0, layers=('inner', 'outer'))
    _check_ramplate(state)
    return _report('gunfire', side, int(damage), before, state, left, went_internal, passed_through)


TARGET_PARTS = ('body', 'turret', 'top', 'rider')     # plus 'tire:<id>'


def tire_by_id(state, tire_id):
    return next((t for t in state.get('tires') or [] if t['id'] == tire_id), None)


def _roll2(rng):
    return [rng.randint(1, 6), rng.randint(1, 6)]


def _shot_at_tire(state, tire_id, damage, sixes=0, rng=None, side=None, rolls=None):
    """A tire (or a cycle's exposed wheel) takes the hit. Its wheelguard first (1d: 1-4, a cycle's 1-5), then - from the side - its
    armored hub (1d: 1-4); what blows through or gets past them hits the tire. Leftover hits have no effect. Returns the points
    taken by the guard, hub and tire together."""
    rng = rng or random
    rolls = rolls if rolls is not None else []
    taken, left = 0, max(0, int(damage))
    g = (state.get('wheelguards') or {}).get(tire_id)
    if g and g['dp'] > 0 and left > 0:
        r = rng.randint(1, 6)
        stops = int(g.get('stops', GUARD_STOPS))
        if r <= stops:
            a, left = _armor_absorb(g, left, 'gunfire', sixes)
            taken += a
            rolls.append({'rolls': [r], 'caption': f"wheelguard ({tire_id.replace('_', ' ')}): 1-{stops} stops it, rolled {r} - the wheelguard takes {a}"
                                                    + (f", {left} gets through" if left else '')})
        else:
            rolls.append({'rolls': [r], 'caption': f"wheelguard ({tire_id.replace('_', ' ')}): 1-{stops} stops it, rolled {r} - bypassed"})
    h = (state.get('hubs') or {}).get(tire_id)
    if h and h['dp'] > 0 and left > 0 and SIDE_ALIASES.get(str(side or '').lower()) in ('left', 'right'):
        r = rng.randint(1, 6)
        if r <= HUB_STOPS:
            a, left = _armor_absorb(h, left, 'gunfire', sixes)
            taken += a
            rolls.append({'rolls': [r], 'caption': f"armored hub ({tire_id.replace('_', ' ')}): 1-{HUB_STOPS} stops it, rolled {r} - the hub takes {a}"
                                                    + (f", {left} gets through" if left else '')})
        else:
            rolls.append({'rolls': [r], 'caption': f"armored hub ({tire_id.replace('_', ' ')}): 1-{HUB_STOPS} stops it, rolled {r} - bypassed"})
    t = tire_by_id(state, tire_id)
    if t is not None and left > 0:
        taken += _take(t, left)
    return taken


def _shot_at_turret(state, damage, sixes, rng):
    """Top armor, then ONE of the turret (top) weapons; whatever is left passes above the car."""
    left = _hit_armor(state, 'top', damage, 'gunfire', sixes)
    weapons = _weapons_on(state, 'top')
    if left > 0 and weapons:
        left -= _take(rng.choice(weapons), left)
    return left


def _cycle_side_table(state, damage, sixes, rng, rolls, side):
    """Cycle hit from the side (or through armor that is gone): 2d - 2-5 the rider, 6-7 the power plant, 8-10 a weapon (rolled again
    with none left), 11-12 a tire. Only that one component is hit; the rest passes through the cycle."""
    for _ in range(12):
        r = _roll2(rng)
        total = sum(r)
        if total <= 5:
            what = 'rider'
        elif total <= 7:
            what = 'power plant'
        elif total <= 10:
            what = 'weapon'
        else:
            what = 'tire'
        if what == 'weapon' and not [w for w in state['weapons'] if w['dp'] > 0]:
            rolls.append({'rolls': r, 'caption': f"cycle hit location ({side}): {total} - a weapon, but none is left: rolled again"})
            continue
        rolls.append({'rolls': r, 'caption': f"cycle hit location ({side}): {total} - the {what}"})
        if what == 'rider':
            return _shot_at_rider(state, damage, sixes)
        if what == 'power plant':
            return damage - (_take(state['engine'], damage) if state['engine'] else 0)
        if what == 'weapon':
            return damage - _take(rng.choice([w for w in state['weapons'] if w['dp'] > 0]), damage)
        tires = [t for t in state.get('tires') or [] if t['dp'] > 0] or list(state.get('tires') or [])
        return damage - (_shot_at_tire(state, rng.choice(tires)['id'], damage, sixes, rng, side, rolls) if tires else 0)   # its wheelguard first
    return damage


def _shot_at_rider(state, damage, sixes):
    rider = state['crew'][0] if state['crew'] else None
    if rider is None or rider['dp'] <= 0 or rider.get('outside'):
        return damage
    return _hit_crew(state, rider, damage, 'gunfire', sixes)[1]


def apply_gunfire_at(state, side, damage, natural_sixes=0, rng=None, target='body', vkind='car', reversed_trike=False):
    """Gunfire with a hit location (rulebook p.38-41). `target` is what was aimed at: 'body' (the vehicle itself), 'tire:<id>', 'turret',
    'top' (a trike's top) or 'rider' (a cycle's rider, from the side). vkind 'cycle' / 'trike' / 'car' (vehicle.kind).
      tire        that tire only; leftover hits have no effect.
      turret      top armor, then one turret weapon; leftover passes above the car. A trike's top: the same if it has a turret,
                  otherwise like any hit on the top.
      cycle       from the front or back 2d: 2-10 the armor (once it is gone the rest goes to the side table), 11-12 the exposed wheel;
                  from the side the side table (_cycle_side_table). Only one component is hit; the rest passes through.
      trike       from the front (the back of a reversed trike) 2d: 11-12 the front wheel (the rest is lost), 2-10 as a car.
    The report carries 'location_rolls' ([{'rolls', 'caption'}]) for the dice the page shows."""
    side = SIDE_ALIASES[side.lower()]
    rng = rng or random
    target = str(target or 'body').lower()
    damage = max(0, int(damage))
    rolls = []
    if target == 'body' and vkind == 'trike':
        nose = 'back' if reversed_trike else 'front'
        if side == nose:
            r = _roll2(rng)
            if sum(r) >= 11:
                rolls.append({'rolls': r, 'caption': f"trike hit from the {side}: {sum(r)} - the {side} wheel is hit"})
                target = f"tire:{nose}"
            else:
                rolls.append({'rolls': r, 'caption': f"trike hit from the {side}: {sum(r)} - the {side} armor"})
    if target == 'body' and vkind != 'cycle':
        rep = apply_gunfire(state, side, damage, natural_sixes, rng)
        rep['location_rolls'] = rolls
        return rep
    before = copy.deepcopy(state)
    if target.startswith('tire:'):
        left = damage - _shot_at_tire(state, target[5:], damage, natural_sixes, rng, side, rolls)
        where = f"tire {target[5:]}"
    elif target in ('turret', 'top') and (target == 'turret' or _weapons_on(state, 'top')):
        left = _shot_at_turret(state, damage, natural_sixes, rng)
        where = 'turret'
    elif target == 'top':
        rep = apply_gunfire(state, 'top', damage, natural_sixes, rng)
        rep['location_rolls'] = rolls
        return rep
    elif target == 'rider':
        left = _shot_at_rider(state, damage, natural_sixes)
        where = 'rider'
    else:                                                             # a cycle, hit as a whole
        if side in ('front', 'back'):
            r = _roll2(rng)
            if sum(r) >= 11:
                rolls.append({'rolls': r, 'caption': f"cycle hit from the {side}: {sum(r)} - the exposed {side} wheel"})
                left = damage - _shot_at_tire(state, side, damage, natural_sixes, rng, side, rolls)
            else:
                rolls.append({'rolls': r, 'caption': f"cycle hit from the {side}: {sum(r)} - the {side} armor"})
                left = _hit_armor(state, side, damage, 'gunfire', natural_sixes)
                if left > 0:
                    left = _cycle_side_table(state, left, natural_sixes, rng, rolls, side)
        else:
            left = _cycle_side_table(state, damage, natural_sixes, rng, rolls, side)
        where = 'cycle'
    _check_ramplate(state)
    rep = _report('gunfire', side, damage, before, state, left, False)
    rep['went_internal'] = any(not re.match(r'^\w+ (outer|inner) armor$', ch['what']) for ch in rep['changes'])
    rep['location'] = where
    rep['location_rolls'] = rolls
    return rep


def apply_collision(state, side, damage):
    """Collision damage on one side of the car that was hit (front and back are taken in line; the others are shared).
    What the internal components cannot absorb passes through to the opposite side: its inner armor, then its outer armor."""
    side = SIDE_ALIASES[side.lower()]
    before = copy.deepcopy(state)
    left = _hit_armor(state, side, max(0, int(damage)), 'collision', 0)
    went_internal = left > 0
    passed_through = 0
    if left > 0:
        left = (_internal_collision_in_line if side in ('front', 'back') else _internal_collision_shared)(state, side, left)
    if left > 0:                                                      # through the car and out the other side, from the inside
        passed_through = left
        left = _hit_armor(state, OPPOSITE_SIDE[side], left, 'collision', 0, layers=('inner', 'outer'))
    _check_ramplate(state)
    return _report('collision', side, int(damage), before, state, left, went_internal, passed_through)


# ───────────────────────────────────────── questions the game will ask ─────────────────────────────────────────
def engine_working(state):
    return bool(state['engine'] and state['engine']['dp'] > 0)


def weapon_working(state, weapon_id):
    return any(w['id'] == weapon_id and w['dp'] > 0 for w in state['weapons'])


def crew_dead(state, crew_id):
    return any(c['id'] == crew_id and c['dp'] <= 0 for c in state['crew'])


# ───────────────────────────────────────── collision damage: dice from the SPEED_CONTROL table ─────────────────────────────────────────
RNG = None                       # tests put a fixed random.Random here; None means random.SystemRandom
_RAM = re.compile(r'^\s*(\d+)\s*d\s*(?:-\s*(\d+))?\s*$', re.I)


def parse_ram(ram):
    """The 'ram' entry of SPEED_CONTROL as (dice, minus): '35d' -> (35, 0), '1d-4' -> (1, 4); None or '' -> (0, 0)."""
    m = _RAM.match(str(ram)) if ram else None
    return (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)


def collision_net_speed(kind, mover_speed, other_speed=0, opposite=False):
    """The speed the collision is worked out at (then looked up in SPEED_CONTROL for its dice).
    Head-on: the two speeds added. Rear-end: their difference. T-bone and wall: the mover's speed.
    Sideswipe: a quarter of the difference (cars going the same way, or nearly) or of the sum (cars going opposite ways),
    rounded to the nearest 5 mph, with an exact half going up (2.5 -> 5)."""
    a, b = abs(float(mover_speed)), abs(float(other_speed))
    if kind == 'head-on':
        return a + b
    if kind == 'rear-end':
        return abs(a - b)
    if kind == 'sideswipe':
        quarter = ((a + b) if opposite else (max(a, b) - min(a, b))) / 4.0
        return int(math.floor(quarter / 5.0 + 0.5)) * 5
    return a                                           # 't-bone', 'wall'


def ram_roll(net_speed, rng=None):
    """Rolls the collision dice for a net speed: the number of d6 comes from SPEED_CONTROL[speed]['ram'] in game_tables.py
    (200 mph is '35d': 35 dice). 'Nd-M' means N dice minus M. Returns the expression, every die, and the damage."""
    from game_tables import get_speed_control
    rng = rng or RNG or random.SystemRandom()
    expression = get_speed_control(int(net_speed))['ram']
    count, minus = parse_ram(expression)
    rolls = [rng.randint(1, 6) for _ in range(count)]
    total = sum(rolls)
    return {'net_speed': int(net_speed), 'expression': expression, 'count': count, 'modifier': -minus,
            'rolls': rolls, 'total': total, 'damage': max(0, total - minus)}




RAMPLATE_BONUS = 2      # a ramplate that makes contact adds this many points per die to the damage the OTHER car takes ...
RAMPLATE_GUARD = 1      # ... and takes this many points per die off the damage its own car takes (a die showing 1 stays 1)


def has_ramplate(design):
    """True when the design lists a Ramplate among its accessories (self.selected_accessory_N, quantity self.accessory_N_qty).
    A ramplate is always mounted on the front."""
    for k in range(40):
        name = str(design.get(f'self.selected_accessory_{k}') or '')
        if 'ramplate' in name.lower().replace(' ', '').replace('-', '') and _int(design.get(f'self.accessory_{k}_qty'), 1) > 0:
            return True
    return False


def ramplate_damage(rolls, minus, own_plate, other_plate):
    """The damage one car takes from a collision roll. own_plate: this car's ramplate made contact (each die counts 1 less,
    but a 1 stays 1); other_plate: the other car's ramplate made contact (each die counts 2 more). Then the roll's minus."""
    per_die = [(max(1, d - RAMPLATE_GUARD) if own_plate else d) + (RAMPLATE_BONUS if other_plate else 0) for d in rolls]
    return max(0, sum(per_die) - minus)


_KIND_NAME = {'head-on': 'Head-on', 'rear-end': 'Rear-end', 't-bone': 'T-bone', 'sideswipe': 'Sideswipe', 'wall': 'Wall'}


def collision_damage_orders(res, mover, speeds, rng=None, first_id=1, id_prefix='', ramplates=()):
    """Turns resolve_move()'s result into dice rolls and damage orders. `speeds` are the speeds BEFORE the collision changed them.
    One roll per impact; each car involved takes it on the side that was hit; a wall hits the mover only.
    `ramplates` is the set of players whose car has a ramplate: when a car's FRONT makes contact and it has one, the other car takes
    2 more per die and this car 1 less per die (see ramplate_damage), so the two cars may take different amounts.
    Returns (orders, rolls): orders are [{'owner', 'side', 'points', 'why', 'roll'}]; rolls are the dice events the clients show,
    each with an id ('<id_prefix>C<n>', e.g. 'T1P3M-C1': the prefix keeps ids unique across phase files), the expression, every die,
    a caption, and 'damage_to' {player: points}."""
    if not res.get('collided'):
        return [], []
    v1 = speeds.get(mover, 0)
    ramplates = set(ramplates or ())
    orders, rolls = [], []

    def add_roll(kind, net, between):
        roll = ram_roll(net, rng)
        roll.update({'id': f'{id_prefix}C{first_id + len(rolls)}', 'kind': kind, 'between': between})
        rolls.append(roll)
        return roll

    def worked(roll):
        return f"{roll['total']} - {-roll['modifier']} = {roll['damage']}" if roll['modifier'] else f"{roll['damage']}"

    if res.get('impacts'):
        for imp in res['impacts']:
            rel = abs(((float(imp['struck_heading']) - float(imp['mover_heading']) + 180.0) % 360.0) - 180.0)
            other = imp['owner']
            roll = add_roll(imp['type'], collision_net_speed(imp['type'], v1, speeds.get(other, 0), opposite=rel >= 90.0), [mover, other])
            mover_face, struck_face = imp.get('mover_face') or 'front', imp.get('struck_face') or 'front'
            mover_plate = mover in ramplates and mover_face == 'front'
            other_plate = other in ramplates and struck_face == 'front'
            minus = -roll['modifier']
            to_mover = ramplate_damage(roll['rolls'], minus, mover_plate, other_plate)
            to_other = ramplate_damage(roll['rolls'], minus, other_plate, mover_plate)
            roll['damage_to'] = {mover: to_mover, other: to_other}
            roll['ramplates'] = [p for p, on in ((mover, mover_plate), (other, other_plate)) if on]
            head = f"{_KIND_NAME.get(imp['type'], imp['type'])} at {roll['net_speed']} mph: {roll['expression']} = {worked(roll)} damage"
            if roll['ramplates']:
                roll['caption'] = f"{head}; ramplate ({', '.join(roll['ramplates'])}): {mover} takes {to_mover}, {other} takes {to_other}"
            else:
                roll['caption'] = f"{head} to each car"
            if to_mover > 0:
                orders.append({'owner': mover, 'side': mover_face, 'points': to_mover, 'why': f"{imp['type']} with {other}" + (' (ramplate)' if roll['ramplates'] else ''), 'roll': roll['id'],
                               'at_pose': imp.get('mover_pose')})       # where the car was when it hit (debris goes there)
            if to_other > 0:
                orders.append({'owner': other, 'side': struck_face, 'points': to_other, 'why': f"{imp['type']} by {mover}" + (' (ramplate)' if roll['ramplates'] else ''), 'roll': roll['id'],
                               'at_pose': imp.get('struck_pose')})      # before it was pushed or pivoted
    else:
        roll = add_roll('wall', collision_net_speed('wall', v1), [mover])
        mover_face = res.get('mover_face') or 'front'
        mover_plate = mover in ramplates and mover_face == 'front'     # walls cannot be damaged (yet), so only the guard applies
        to_mover = ramplate_damage(roll['rolls'], -roll['modifier'], mover_plate, False)
        roll['damage_to'] = {mover: to_mover}
        roll['ramplates'] = [mover] if mover_plate else []
        roll['caption'] = f"Wall at {roll['net_speed']} mph: {roll['expression']} = {worked(roll)} damage" + (f"; ramplate: {mover} takes {to_mover}" if mover_plate else '')
        if to_mover > 0:
            orders.append({'owner': mover, 'side': mover_face, 'points': to_mover, 'why': 'wall' + (' (ramplate)' if mover_plate else ''), 'roll': roll['id'],
                           'at_pose': res.get('impact_pose')})
    return orders, [r for r in rolls if r['count'] > 0]

"""
gunfire.py - what happens after a shot hits: the weapon's damage dice, the side of the target that is hit, and the record of the shot.

Pure rules, no file or database access. The server rolls the damage dice (so both players see the same numbers); the page only shows them.

    weapon = weapon_info(shooter_snapshot, 'weapon-1-1')              # name, facing and damage string from the design
    shot   = resolve_gunfire_shot('admin', 'test2', [weapon], attacker_car, defender_car, hit=True, to_hit={...}, first_id=1)
    shot['orders']  -> damage orders for damage_io.apply_damage_orders     (a hit only)
    shot['rolls']   -> the dice events the clients show                    (a hit only)
    shot['record']  -> the FireRecord to write into the combat file        (hit or miss)

The side that is hit is the target's own side facing the shooter's weapon: determine_relative_arc with the roles swapped
(the same positions and arc rules calculate_live_to_hit uses).
"""
import random
import re

import damage as _damage

_DICE = re.compile(r'^\s*(\d+)\s*d\s*(\d+)?\s*(?:([+-])\s*(\d+))?\s*(?:[x*]\s*(\d+))?\s*(.*)$', re.I)


def parse_damage_dice(label):
    """A weapon's damage string as dice: '1D' -> 1d6; '3D+2'; '2D-1'; '2D x 2'. Anything after the dice, such as the '(4/3)' in
    '1D (4/3)', is kept untouched in 'note' - it is not interpreted. parsed is False when there are no dice in the string."""
    m = _DICE.match(str(label or ''))
    if not m:
        return {'count': 0, 'sides': 6, 'flat': 0, 'multiplier': 1, 'note': str(label or ''), 'parsed': False}
    return {'count': int(m.group(1)), 'sides': int(m.group(2) or 6), 'flat': int(m.group(4) or 0) * (-1 if m.group(3) == '-' else 1),
            'multiplier': int(m.group(5) or 1), 'note': m.group(6).strip(), 'parsed': True}


def roll_gunfire_damage(label, rng=None):
    """Rolls a weapon's damage. Returns every die, the damage, and how many dice came up a natural 6 (they wear metal armor down)."""
    spec = parse_damage_dice(label)
    rng = rng or _damage.RNG or random.SystemRandom()
    rolls = [rng.randint(1, spec['sides']) for _ in range(spec['count'])]
    total = (sum(rolls) + spec['flat']) * spec['multiplier']
    return {'expression': str(label), 'count': spec['count'], 'sides': spec['sides'], 'flat': spec['flat'], 'multiplier': spec['multiplier'],
            'rolls': rolls, 'total': total, 'damage': max(0, total), 'natural_sixes': sum(1 for r in rolls if r == 6),
            'note': spec['note'], 'parsed': spec['parsed']}


def part_label(part):
    """'tire:back_left' -> 'back left tire'; 'turret', 'top', 'rider', 'body'."""
    part = str(part or 'body')
    if part.startswith('tire:'):
        return f"{part[5:].replace('_', ' ')} tire"
    return {'body': 'the vehicle', 'top': 'top'}.get(part, part)


def weapon_info(snapshot, weapon_id):
    """A single weapon from the shooter's design snapshot: 'weapon-1-2' is the second weapon of the first weapon group.
    Returns {'id', 'name', 'facing', 'damage', 'to_hit_label'} or None."""
    m = re.match(r'^weapon-(\d+)-(\d+)$', str(weapon_id or ''))
    if not m:
        return None
    g = int(m.group(1)) - 1
    name = snapshot.get(f'self.selected_sub_weapon_{g}_canvas')
    if not name or not (1 <= int(m.group(2)) <= int(float(snapshot.get(f'self.var_sub_weapon_{g}_qty') or 0))):
        return None
    return {'id': weapon_id, 'name': str(name), 'facing': str(snapshot.get(f'self.weapon_armor_facing_{g}', 'Front')).strip().title(),
            'damage': snapshot.get(f'self.label_sub_weapon_{g}_damage'), 'to_hit_label': snapshot.get(f'self.label_sub_weapon_{g}_tohit')}


def shot_geometry(attacker, defender, facing, geometry=None):
    """Where the shot comes from and where it lands. Uses the same positions as calculate_live_to_hit.
    arc: which of the shooter's arcs the target is in (a weapon can only fire into its own); side: the target's own side facing the shooter."""
    if geometry is None:
        try:
            from combat_geometry import CombatGeometryEngine as geometry
        except ImportError:
            from combat_geometry_stub import CombatGeometryEngine as geometry
    ax, ay, ao = float(attacker['local_starting_x_qty']), float(attacker['local_starting_y_qty']), float(attacker['orientation'])
    dx, dy, do = float(defender['local_starting_x_qty']), float(defender['local_starting_y_qty']), float(defender['orientation'])
    w_x, w_y = geometry.get_weapon_origin(ax, ay, ao, facing)
    return {'weapon_origin': (w_x, w_y), 'arc': geometry.determine_relative_arc(w_x, w_y, ao, dx, dy),
            'side': geometry.determine_relative_arc(dx, dy, do, w_x, w_y).lower()}


def resolve_gunfire_shot(shooter, target, weapons, attacker, defender, hit, to_hit=None, geometry=None, rng=None, first_id=1,
                         when=(1, 1), crew_id=None, id_prefix='', target_part=None):
    """One shot (or one linked volley: several weapons fired together). Always returns the FireRecord; a hit also rolls the damage
    of each weapon and orders it onto the side of the target that faces the shooter. Event ids run G<first_id>, G<first_id + 1>, ...
    id_prefix (e.g. 'T1P1C-') keeps the ids unique through the whole game, as the collision dice do."""
    orders, rolls, shots = [], [], []
    for w in weapons:
        geo = shot_geometry(attacker, defender, w['facing'], geometry)
        shot = {'weapon_id': w['id'], 'weapon': w['name'], 'facing': w['facing'], 'arc': geo['arc'], 'side': geo['side']}
        if hit:
            roll = roll_gunfire_damage(w['damage'], rng)
            ev_id = f'{id_prefix}G{first_id + len(rolls)}'
            worked = f"{roll['total']}" if not roll['flat'] and roll['multiplier'] == 1 else f"{sum(roll['rolls'])}{roll['flat']:+d}" + (f" x {roll['multiplier']}" if roll['multiplier'] != 1 else '') + f" = {roll['total']}"
            sixes = f" ({roll['natural_sixes']} natural 6{'s' if roll['natural_sixes'] != 1 else ''})" if roll['natural_sixes'] else ''
            aimed = f" ({part_label(target_part)})" if target_part and target_part != 'body' else ''
            caption = f"{w['name']} from {shooter} hits {target}'s {geo['side']}{aimed}: {roll['expression']} = {worked} damage{sixes}"
            rolls.append({'id': ev_id, 'kind': 'gunfire', 'between': [shooter, target], 'expression': roll['expression'], 'count': roll['count'],
                          'modifier': roll['flat'], 'rolls': roll['rolls'], 'total': roll['total'], 'damage': roll['damage'],
                          'natural_sixes': roll['natural_sixes'], 'caption': caption})
            shot.update(roll=ev_id, damage=roll['damage'], natural_sixes=roll['natural_sixes'], parsed=roll['parsed'])
            if roll['damage'] > 0:
                orders.append({'owner': target, 'side': geo['side'], 'points': roll['damage'], 'source': 'gunfire',
                               'natural_sixes': roll['natural_sixes'], 'why': f"{w['name']} from {shooter}", 'roll': ev_id,
                               'target': target_part or 'body'})
        shots.append(shot)
    record = {'FireRecord': 'FireRecord', 'round': when[0], 'phase': when[1], 'shooter': shooter, 'target': target, 'crew_id': crew_id,
              'weapon_ids': [w['id'] for w in weapons], 'hit': bool(hit), 'to_hit': to_hit or {}, 'shots': shots,
              'dice': rolls, 'resolved': False}
    return {'record': record, 'orders': orders, 'rolls': rolls}

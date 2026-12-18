"""
fire.py - vehicular fire and explosion, gas tanks and gas engine damage (rulebook pp.42-43, 69-71).

During a turn, note_damage() looks at each damage report a car takes and remembers what may set it on fire ('fire_risk' in its
snapshot) - it does not roll yet - and rolls the Engine Critical Damage Table at once for a gas engine that was hit:

  * power plant, flamethrower or flaming oil jet hit by enemy fire: 2 in 6 (4 in 6 if the hit came from a laser, flamethrower,
    incendiary ammunition or a flaming oil jet)
  * gas engines: 1 in 6 if the engine takes 5+ points in the turn, 2 in 6 if it takes more than half its DP in the turn, 2 in 6 on a
    'Fuel System' critical; a breached gas tank 3 in 6 (economy or heavy-duty) or 2 in 6 (racing or duelling); +1 if the damage came
    from a laser, flamethrower, incendiary ammunition or flaming oil

At the end of the turn, end_of_turn() for each car, in the rulebook's order:
  1. each fire risk of the turn rolls 1d (fire on that number or less); a Crash Table 'burning' result is already a fire
  2. a burning car with a fire extinguisher rolls to put it out: FE 3 in 6, IFE 4 in 6, PFE 2 in 6 (gas engine: 2, 3, 1)
  3. still burning: 1 hit to each occupant (body armor first), each component (weapons, power plant, gas tank, tires) and the armor
     on each side (outer armor first; fireproof armor does not burn)
  4. still burning, with a gas engine or a volatile weapon (flamethrower, flaming oil jet, rockets, missiles, AT gun, tank gun):
     1d, a 1 explodes it (2 in 6 with both). An explosion kills everyone aboard, leaves wreck debris where the car was, and does 1d to
     the facing side of every vehicle within 2"
Optional Fire Rules ("alternate burn mods", rulebook p.43; the game's alt_burn_mods flag, passed to end_of_turn as alt=True):
as well as the 1d chances above (both are rolled - the house rule), every fiery hit adds its weapon's Fire Modifier (the Vehicular Fire Table, ALT_FIRE_TABLE), which
keeps counting for its Burn Duration in turns after the hit; a hit on a gas engine adds +2 and a breached gas tank +3; driving
through flaming oil adds 3 (2 turns), through a burning flame cloud 3 (1 turn). All of them add up: at the end of the turn the car
catches fire on 2d at or under the total. Fireproof armor stays fireproof: with it, a fiery hit counts only if it damaged the
power plant, a flamethrower or a flaming oil jet. Both kinds of risk are noted during the turn ('fire_risk', 'fire_mods'); the
end of the turn always rolls the 1d chances, and with burn mods on, then the 2d roll if the car is not already burning. Extinguishers, burning damage and explosions are the same under both.
A gas engine destroyed outright stops: the car slows 5 mph a turn. Gas engine criticals that matter in a combat measured in seconds:
transmission (acceleration -5 and top speed -10 each turn), radiator and oil system (the engine may seize), fuel system (stalls in
1d+3 turns; fire risk), disaster (slows 15 mph a turn to 20 mph, then dies 5 turns later), 13+ disaster and fire.
"""
import math
import random
import re

import damage as _damage
import vehicle

FIERY_SOURCES = re.compile(r'laser|flamethrower|\bft\b|incendiary|flaming oil|\bfoj\b|napalm|flame cloud', re.I)
BURNABLE_WEAPONS = re.compile(r'flamethrower|flaming oil', re.I)
VOLATILE_WEAPONS = re.compile(r'flamethrower|flaming oil|rocket|missile|\brl\b|\bmml\b|\bmfr\b|anti-tank|\batg\b|tank gun|mini-rocket|wgm|rgm', re.I)
EXTINGUISH = {'FE': (3, 2), 'IFE': (4, 3), 'PFE': (2, 1)}     # (chance in 6, chance in 6 with a gas engine)
EXPLOSION_RANGE_IN = 2.0


def _rng(rng=None):
    return rng or _damage.RNG or random.SystemRandom()


def _state(record):
    st = record.get('damage_state')
    if not isinstance(st, dict):
        st = record['damage_state'] = _damage.build_damage_state(record)
    return st


def tank_kind(record):
    t = str(record.get('self.selected_gas_tank') or '').lower()
    if 'duel' in t:
        return 'duelling'
    if 'racing' in t:
        return 'racing'
    if 'heavy' in t or 'hd' in t:
        return 'heavy-duty'
    return 'economy'


def has_volatile(record):
    return any(VOLATILE_WEAPONS.search(str(w.get('name', ''))) and w.get('dp', 1) > 0 for w in _state(record).get('weapons') or [])


# The Vehicular Fire Table (p.43): (pattern on the weapon, fire modifier, burn duration in turns). First match wins.
ALT_FIRE_TABLE = [
    (r'heavy[- ]duty flamethrower|\bhdft\b', 5, 3),
    (r'portable flamethrower', 3, 2),
    (r'light flamethrower', 2, 3),
    (r'flamethrower|\bft\b', 4, 3),
    (r'flaming oil', 3, 2),
    (r'flame cloud', 3, 1),
    (r'napalm', 4, 3),
    (r'thermite', 2, 1),
    (r'incendiary.*(mini-rocket|mini rocket)|(mini-rocket|mini rocket).*incendiary', 1, 0),
    (r'incendiary.*(heavy rocket|\bhr\b|wgm|rgm|stinger)|(heavy rocket|wgm|rgm|stinger).*incendiary', 4, 3),
    (r'incendiary.*(medium rocket|\bmr\b)|(medium rocket).*incendiary', 3, 2),
    (r'incendiary.*(light rocket|\blr\b)|(light rocket).*incendiary', 2, 1),
    (r'incendiary.*\bmfr\b|\bmfr\b.*incendiary', 0.5, 1),
    (r'incendiary.*\bmml\b|\bmml\b.*incendiary', 2, 1),
    (r'incendiary.*(rocket launcher|\brl\b)|(rocket launcher|\brl\b).*incendiary', 3, 2),
    (r'incendiary', 2, 1),                                          # machine gun incendiary ammunition
    (r'light laser', 0, 0),
    (r'heavy laser', 2, 0),
    (r'laser', 1, 0),                                               # medium laser, laser, twin laser
]
ALT_GAS_ENGINE_HIT, ALT_GAS_TANK_BREACH, ALT_FUEL_SYSTEM = 2, 3, 2
COUNTER_WHY = re.compile(r'\(T\d+P\d+')                           # damage from a dropped counter ('flaming oil (T1P3C-D1)')


def alt_fire_rating(weapon):
    """(fire modifier, burn duration) of a weapon on the Vehicular Fire Table, or None if it cannot set a car on fire.
    'weapon' may be a damage order's why ('Flamethrower from admin'). High-temperature flamethrower ammunition: +1, 1 turn."""
    text = str(weapon or '').lower()
    for pat, mod, dur in ALT_FIRE_TABLE:
        if re.search(pat, text):
            if 'high-temp' in text or 'high temp' in text:
                return mod + 1, 1
            return mod, dur
    return None


def add_fire_mod(record, turn, mod, duration, why):
    """An optional-rules fire modifier: counts this turn and for `duration` turns after."""
    if mod <= 0:
        return
    record.setdefault('fire_mods', []).append({'turn': int(turn), 'mod': mod, 'duration': int(duration), 'why': why})


def _active_mods(record, turn):
    return [m for m in record.get('fire_mods') or [] if int(m['turn']) <= turn <= int(m['turn']) + int(m['duration'])]


def _add_risk(record, turn, chance, why):
    risks = [r for r in record.get('fire_risk') or [] if r.get('turn') == turn]
    risks.append({'turn': turn, 'chance': int(min(6, chance)), 'why': why})
    record['fire_risk'] = risks


# ───────────────────────────────────────── while the turn goes on ─────────────────────────────────────────
def note_damage(record, report, turn, source='gunfire', weapon='', rng=None):
    """Called for every damage report a car takes (damage_io.apply_damage_orders, after the state has changed). Records fire risks
    for the end of the turn and rolls the Engine Critical Damage Table for a gas engine that was hit.
    Returns dice events (without ids) for anything rolled now."""
    events = []
    fiery = bool(FIERY_SOURCES.search(str(weapon or '')))
    changes = {str(c.get('what')): (c.get('before'), c.get('after')) for c in report.get('changes') or []}
    gas = vehicle.is_gas(record)
    st = _state(record)
    eng_hit = next(((b, a) for w, (b, a) in changes.items() if w == 'engine'), None)
    # optional fire rules: a fiery weapon's hit adds its fire modifier (behind fireproof armor, only if it reached the power plant,
    # a flamethrower or a flaming oil jet); dropped counters add theirs where the car meets them (dropped.py)
    rating = alt_fire_rating(weapon) if source == 'gunfire' and not COUNTER_WHY.search(str(weapon or '')) else None
    if rating:
        reached = bool(eng_hit) or any(BURNABLE_WEAPONS.search(w) and '(weapon-' in w for w in changes)
        if not vehicle.has_fireproof_armor(record) or reached:
            add_fire_mod(record, turn, rating[0], rating[1], f"hit by {str(weapon).split(' from ')[0]}")
    if eng_hit and gas and int(eng_hit[0] or 0) > int(eng_hit[1] or 0):
        add_fire_mod(record, turn, ALT_GAS_ENGINE_HIT, 0, 'gas engine hit')
    if eng_hit and source == 'gunfire':
        _add_risk(record, turn, 4 if fiery else 2, f"power plant hit by {weapon or 'enemy fire'}")
    for w, (b, a) in changes.items():
        if source == 'gunfire' and BURNABLE_WEAPONS.search(w) and '(weapon-' in w:
            _add_risk(record, turn, 4 if fiery else 2, f"{w.split(' (')[0]} hit")
    if gas and eng_hit:
        taken = int(eng_hit[0] or 0) - int(eng_hit[1] or 0)
        tally = record.get('engine_hits') or {}
        if tally.get('turn') != turn:
            tally = {'turn': turn, 'points': 0, 'risk5': False, 'riskhalf': False}
        tally['points'] += taken
        eng_max = int((st.get('engine') or {}).get('max') or 0)
        if tally['points'] >= 5 and not tally['risk5']:
            tally['risk5'] = True
            _add_risk(record, turn, 1 + (1 if fiery else 0), 'gas engine took 5+ points this turn')
        if eng_max and tally['points'] * 2 > eng_max and not tally['riskhalf']:
            tally['riskhalf'] = True
            _add_risk(record, turn, 2 + (1 if fiery else 0), 'gas engine took more than half its DP this turn')
        record['engine_hits'] = tally
        if int(eng_hit[1] or 0) > 0:
            events += engine_critical(record, taken, turn, rng)
        else:
            record['engine_dead'] = True
            events.append({'kind': 'engine', 'rolls': [], 'caption': 'gas engine destroyed: it stops - the car slows 5 mph a turn'})
    tank = changes.get('gas tank')
    if tank and int(tank[0] or 0) > int(tank[1] or 0) and not record.get('tank_breached'):
        record['tank_breached'] = True
        k = tank_kind(record)
        leak_die = _rng(rng).randint(1, 6)
        leak = leak_die * (5 if k in ('racing', 'duelling') else 20)
        _add_risk(record, turn, (2 if k in ('racing', 'duelling') else 3) + (1 if fiery else 0), f"{k} gas tank breached")
        add_fire_mod(record, turn, ALT_GAS_TANK_BREACH, 0, f"{k} gas tank breached")
        events.append({'kind': 'fuel', 'rolls': [leak_die], 'caption': f"{k} gas tank breached: {leak}% of the fuel leaks out"})
    return events


ENGINE_CRITS = {8: 'transmission', 9: 'radiator', 10: 'oil system', 11: 'fuel system', 12: 'disaster'}


def engine_critical(record, points, turn, rng=None):
    """Engine Critical Damage Table (p.71): 2d + 1 per full 5 points of this hit."""
    r = _rng(rng)
    events = []
    bonus = int(points) // 5
    dice = [r.randint(1, 6), r.randint(1, 6)]
    total = sum(dice) + bonus
    if total == 7:                                         # hideous grinding: roll again, ignoring anything below 7
        again = [r.randint(1, 6), r.randint(1, 6)]
        dice += again
        total = max(7, sum(again) + bonus)
    trouble = record.get('engine_trouble') or {}
    if total <= 7:
        what = 'no immediate effect' if total < 7 else 'hideous grinding noises, nothing more (yet)'
    elif total >= 13:
        what = 'DISASTER and FIRE: the car slows 15 mph a turn to 20 mph, the engine dies 5 turns later, and the car is burning'
        trouble.setdefault('disaster', turn)
        record['burning'] = True
    else:
        kind = ENGINE_CRITS[total]
        if kind == 'transmission':
            trouble['transmission'] = int(trouble.get('transmission', 0)) + 1
            what = 'transmission hit: acceleration -5 and top speed -10 every turn'
        elif kind == 'radiator':
            trouble.setdefault('radiator', turn)
            what = 'radiator: from 10 turns from now, the engine seizes on a 6 each turn'
        elif kind == 'oil system':
            trouble.setdefault('oil', turn)
            what = 'oil system: from 3 turns from now, the engine seizes on a 6 each turn (an oil slick is left behind)'
        elif kind == 'fuel system':
            trouble.setdefault('fuel', {'turn': turn, 'stall_in': r.randint(1, 6) + 3})
            _add_risk(record, turn, 2, 'fuel system damage')
            add_fire_mod(record, turn, ALT_FUEL_SYSTEM, 0, 'fuel system damage')
            what = f"fuel system: the engine stalls in {trouble['fuel']['stall_in']} turns; it may catch fire"
        else:
            trouble.setdefault('disaster', turn)
            what = 'DISASTER: the car slows 15 mph a turn to 20 mph, and the engine dies 5 turns later'
    record['engine_trouble'] = trouble
    events.append({'kind': 'engine', 'rolls': dice, 'modifier': bonus,
                   'caption': f"Engine Critical Damage Table: {sum(dice[-2:])}{bonus:+d} = {total}: {what}"})
    return events


def engine_limits(record, accel, top):
    """(acceleration, top speed) after gas engine trouble: transmission hits and a dead engine."""
    t = record.get('engine_trouble') or {}
    hits = int(t.get('transmission', 0) or 0)
    if hits:
        accel = max(0, accel - 5 * hits)
        top = max(0, top - 10 * hits)
    if record.get('engine_dead') or vehicle.power_plant_out(record):
        accel = 0
    return accel, top


def forced_decel(record, speed):
    """(mph a turn, why) the engine forces, or None: a disaster slows 15 a turn to 20 mph. (A dead engine is engine_coast: the driver
    still chooses, as long as he slows at least 5.)"""
    t = record.get('engine_trouble') or {}
    if 'disaster' in t and abs(int(speed)) > 20 and not record.get('engine_dead'):
        return min(15, abs(int(speed)) - 20), 'engine disaster: slows 15 mph a turn to 20 mph'
    return None


ENGINE_COAST = 5                                       # a car with a dead engine slows at least 5 mph a turn


def engine_coast(record, speed):
    """(largest speed change allowed, why) for a car whose engine is dead (a dead gas engine, or the power plant destroyed), else
    None. It cannot accelerate and must slow at least 5 mph a turn; the driver may brake harder (the usual braking choices)."""
    if not (record.get('engine_dead') or vehicle.power_plant_out(record)):
        return None
    return -min(abs(int(speed or 0)), ENGINE_COAST), f'engine dead: no acceleration, slows at least {ENGINE_COAST} mph a turn'


# ───────────────────────────────────────── end of the turn ─────────────────────────────────────────
def _burn_damage(record):
    """1 hit to every occupant (body armor first), every component and the armor on each side. Returns a short summary."""
    st = _state(record)
    hurt = []
    for c in st.get('crew') or []:
        if c['dp'] <= 0 or c.get('outside'):                   # crew on foot are not in the fire
            continue
        if c.get('body_armor', 0) > 0:
            c['body_armor'] -= 1
        else:
            c['dp'] -= 1
            hurt.append(c.get('title', c['id']))
    for w in st.get('weapons') or []:
        if w['dp'] > 0:
            w['dp'] -= 1
    for part in ('engine', 'gas_tank'):
        if st.get(part) and st[part]['dp'] > 0:
            st[part]['dp'] -= 1
    blown = []
    for t in st.get('tires') or []:
        if t['dp'] > 0:
            t['dp'] -= 1
            if t['dp'] == 0:
                blown.append(t['id'])
    if not vehicle.has_fireproof_armor(record):
        for side, layers in (st.get('armor') or {}).items():
            for name in ('outer', 'inner'):
                if layers[name]['dp'] > 0:
                    layers[name]['dp'] -= 1
                    break
    return hurt, blown


def end_of_turn(record, owner, turn, rng=None, alt=False):
    """Fire for one car at the end of a turn. The standard 1d chances are always rolled; alt (the game plays the Optional Fire Rules,
    burn mods) adds the 2d burn-mod roll after them. Returns (dice events without ids, exploded?, tires burned off)."""
    r = _rng(rng)
    events, blown = [], []
    gas = vehicle.is_gas(record)
    for risk in [x for x in record.get('fire_risk') or [] if x.get('turn') == turn]:
        if record.get('burning'):
            break
        die = r.randint(1, 6)
        caught = die <= risk['chance']
        if caught:
            record['burning'] = True
        events.append({'kind': 'fire', 'rolls': [die], 'caption': f"{owner}: {risk['why']} - catches fire on {risk['chance']} or less, rolled {die}"
                                                                  + (' - ON FIRE' if caught else ' - no fire')})
    if alt:                                            # optional rules as well: every fire modifier still burning adds up; 2d at or under
        active = _active_mods(record, turn)
        total = sum(float(m['mod']) for m in active)
        total = int(total) if float(total).is_integer() else total
        if active and total > 0 and not record.get('burning'):
            dice = [r.randint(1, 6), r.randint(1, 6)]
            caught = sum(dice) <= total
            if caught:
                record['burning'] = True
            parts = ', '.join(f"{m['why']} {m['mod']:g}" + (f" (turn {turn - int(m['turn']) + 1} of {int(m['duration']) + 1})"
                                                              if int(m['duration']) else '') for m in active)
            events.append({'kind': 'fire', 'rolls': dice, 'caption': f"{owner}: burn mods {total:g} ({parts}) - catches fire on {total:g} "
                                                                    f"or less on 2d, rolled {sum(dice)}" + (' - ON FIRE' if caught else ' - no fire')})
    record['fire_risk'] = [x for x in record.get('fire_risk') or [] if int(x.get('turn', 0)) > turn]
    record['fire_mods'] = [m for m in record.get('fire_mods') or [] if int(m['turn']) + int(m['duration']) > turn]
    if not record.get('burning'):
        return events, False, blown
    ext = vehicle.extinguisher(record)
    if ext:
        chance = EXTINGUISH[ext][1 if gas else 0]
        die = r.randint(1, 6)
        out = die <= chance
        events.append({'kind': 'fire', 'rolls': [die], 'caption': f"{owner}'s {ext} fights the fire: out on {chance} or less, rolled {die}"
                                                                 + (' - FIRE OUT' if out else ' - still burning')})
        if out:
            record['burning'] = False
            return events, False, blown
    vol = has_volatile(record)                      # what was aboard when the fire took hold (the burning may destroy it)
    hurt, blown = _burn_damage(record)
    events.append({'kind': 'fire', 'rolls': [], 'caption': f"{owner} burns: 1 hit to every occupant, component, tire and side"
                                                         + (f" ({', '.join(hurt)} hurt)" if hurt else '')})
    if gas or vol:
        chance = 2 if (gas and vol) else 1
        die = r.randint(1, 6)
        boom = die <= chance
        events.append({'kind': 'fire', 'rolls': [die], 'caption': f"{owner}: burning with {'a gas engine' if gas else ''}{' and ' if gas and vol else ''}"
                                                                 f"{'volatile weapons' if vol else ''} - explodes on {chance} or less, rolled {die}"
                                                                 + (' - EXPLODES!' if boom else '')})
        if boom:
            for c in _state(record).get('crew') or []:
                if not c.get('outside'):                      # the occupants die; crew on foot do not
                    c['dp'] = 0
            record['wrecked'] = 'exploded'
            record['burning'] = False
            return events, True, blown
    return events, False, blown


def engine_end_of_turn(record, owner, turn, rng=None):
    """Gas engine trouble that develops over the turns: radiator, oil system, fuel system stall, disaster. Returns dice events."""
    t = record.get('engine_trouble') or {}
    if not t or record.get('engine_dead'):
        return []
    r = _rng(rng)
    events = []

    def seize(why):
        record['engine_dead'] = True
        events.append({'kind': 'engine', 'rolls': [], 'caption': f"{owner}: {why} - the engine is dead; the car slows 5 mph a turn"})

    if 'radiator' in t and turn - int(t['radiator']) >= 10:
        die = r.randint(1, 6)
        events.append({'kind': 'engine', 'rolls': [die], 'caption': f"{owner}: radiator overheating - seizes on a 6, rolled {die}"})
        if die == 6:
            seize('the engine seizes')
    if 'oil' in t and turn - int(t['oil']) >= 3 and not record.get('engine_dead'):
        die = r.randint(1, 6)
        events.append({'kind': 'engine', 'rolls': [die], 'caption': f"{owner}: no oil pressure - seizes on a 6, rolled {die}"})
        if die == 6:
            seize('the engine seizes')
            record['oil_slick_due'] = True
    if 'fuel' in t and not record.get('engine_dead'):
        f = t['fuel']
        if turn - int(f['turn']) >= int(f['stall_in']):
            seize('starved of fuel, the engine stalls')
        else:
            _add_risk(record, turn + 1, 2, 'fuel system damage')
            add_fire_mod(record, turn + 1, ALT_FUEL_SYSTEM, 0, 'fuel system damage')
    if 'disaster' in t and turn - int(t['disaster']) >= 5 and not record.get('engine_dead'):
        seize('the engine dies a horrible death')
    record['engine_trouble'] = t
    return events


def explosion_victims(exploded_car, cars):
    """The other cars within 2" of an exploded car's centre: [(car, side facing the blast)]."""
    from combat_modifiers import CombatModifiersEngine as CM
    from collision import HALF_W, HALF_H, GRID
    ex = (float(exploded_car['local_starting_x_qty']) + HALF_W / GRID, float(exploded_car['local_starting_y_qty']) + HALF_H / GRID)
    out = []
    for c in cars:
        if c is exploded_car or c.get('owner') == exploded_car.get('owner'):
            continue
        cc = (float(c['local_starting_x_qty']) + HALF_W / GRID, float(c['local_starting_y_qty']) + HALF_H / GRID)
        if math.hypot(cc[0] - ex[0], cc[1] - ex[1]) <= EXPLOSION_RANGE_IN + 0.5:
            arc = sorted(CM.arcs_of(cc, float(c.get('orientation', 0) or 0), ex))[0]
            side = {'Front': 'front', 'Back': 'back'}.get(arc)
            if side is None:          # a side: which one
                rel = (math.degrees(math.atan2(ex[0] - cc[0], -(ex[1] - cc[1]))) - float(c.get('orientation', 0) or 0)) % 360
                side = 'right' if rel < 180 else 'left'
            out.append((c, side))
    return out

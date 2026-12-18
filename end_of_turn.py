"""
end_of_turn.py - what happens to every car between one turn and the next (called by phase_manager when phase 5 ends):

  * fire (fire.end_of_turn): fire risks are rolled, extinguishers fight fires, burning cars take damage and may explode;
    an exploded car is taken off the map and leaves wreck debris, and does 1d to the facing side of every car within 2"
  * gas engine trouble that develops over time (fire.engine_end_of_turn)
  * handling status recovers (handling.recover_handling)

The dice go into an EndOfTurnRecord appended to the records of the new turn's first file (ids 'T<turn>EOT-E1', ...), so every page
animates them.
"""
import os
import re

import conditions
import damage as _damage
import debris
import fire
import handling
from damage_io import apply_damage_orders, read_snapshot, write_snapshot


AUTO_FIRE_HOOK = None      # web_server.automatic_fire(game_dir, records, turn): weapons on automatic fire at the end of movement


def _owner_by_position(records):
    out = {}
    for r in records:
        if r.get('CarPosition') == 'CarPosition':
            out[str(r.get('player_number'))] = r.get('owner')
    return out


def alt_burn_mods(game_dir):
    """Whether the game plays the Optional Fire Rules (games.alt_burn_mods; the game id is its folder's name)."""
    try:
        import database
        game = database.get_game(os.path.basename(os.path.normpath(game_dir)))
        return bool(game and game.get('alt_burn_mods'))
    except Exception as err:
        print(f"[EOT] could not read alt_burn_mods: {err}")
        return False


def run(game_dir, records, turn, rng=None):
    """Applies the end of `turn` to every player's snapshot; changes `records` (the records carried into the next turn: an exploded
    car's CarPosition is removed and wreck counters added). Returns the EndOfTurnRecord (or None if nothing was rolled)."""
    rng = rng or _damage.RNG or __import__('random').SystemRandom()
    if AUTO_FIRE_HOOK is not None:
        try:
            AUTO_FIRE_HOOK(game_dir, records, turn)
        except Exception as err:
            import traceback
            traceback.print_exc()
            print(f"[EOT ERROR] automatic fire: {err}")
    owners = _owner_by_position(records)
    paths = {}
    for name in sorted(os.listdir(game_dir)):
        m = re.match(r'^player_(\d+)_', name)
        if m:
            paths[owners.get(m.group(1), f'player {m.group(1)}')] = os.path.join(game_dir, name)
    events, log = [], []
    exploded = []
    alt = alt_burn_mods(game_dir)
    for owner, path in paths.items():
        rec, wrapped = read_snapshot(path)
        if rec is None or rec.get('wrecked') == 'exploded':
            continue
        try:
            fev, boom, blown = fire.end_of_turn(rec, owner, turn, rng, alt=alt)
            fev += fire.engine_end_of_turn(rec, owner, turn, rng)
            car = next((r for r in reversed(records) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == owner), None)
            if blown and not boom:
                ctx = handling.Ctx(f"T{turn}P5M.txt", 1, rng)
                handling.tire_blowouts(rec, owner, blown, int(float((car or {}).get('current_speed', 0) or 0)), ctx)
                fev += [{k: v for k, v in e.items() if k != 'id'} for e in ctx.events]
            for e in fev:
                e.setdefault('between', [owner])
            events += fev
            if boom:
                exploded.append((owner, car, rec))
        except Exception as err:
            print(f"[EOT ERROR] fire for {owner}: {err}")
        before, after = handling.recover_handling(rec)
        log.append(f"{owner}: handling {before:g} -> {after:g} (class {rec.get('max_hc')})")
        if os.path.exists(conditions.path_for(game_dir)):      # the game's weather and road surface, for next turn's handling
            rec['conditions'] = conditions.load(game_dir)
        write_snapshot(path, rec, wrapped)
    for owner, car, rec in exploded:
        if car is None:
            continue
        ids = {c.get('id') for c in debris.counters_in(records)}
        records.extend(debris.wreck_counters(car, float(rec.get('total_weight', 0) or 0), owner, f"T{turn}P5M.txt", ids,
                                             debris.counters_in(records), rng=rng))
        cars = [r for r in records if r.get('CarPosition') == 'CarPosition']
        orders = []
        for other, side in fire.explosion_victims(car, cars):
            d = rng.randint(1, 6)
            events.append({'kind': 'explosion', 'rolls': [d], 'between': [owner, other['owner']], 'damage': d,
                           'caption': f"{owner} explodes: {d} damage to {other['owner']}'s {side}"})
            orders.append({'owner': other['owner'], 'side': side, 'points': d, 'source': 'gunfire', 'natural_sixes': 0,
                           'why': f"explosion of {owner}"})
        if orders:
            apply_damage_orders(paths, orders, f"T{turn}P5M.txt")
        records[:] = [r for r in records if not (r.get('CarPosition') == 'CarPosition' and r.get('owner') == owner)]
        log.append(f"{owner} exploded and is gone")
    import dropped
    log += dropped.age(records, turn)                  # paint washes away, flaming oil and flame clouds burn out into smoke
    for owner, path in paths.items():                  # an engine whose oil system failed leaves an oil slick behind it
        rec, wrapped = read_snapshot(path)
        car = next((r for r in reversed(records) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == owner), None)
        if rec is not None and rec.pop('oil_slick_due', None) and car is not None:
            from placement import project_destination
            x, y = project_destination('Back', car.get('orientation', 0), float(car['local_starting_x_qty']), float(car['local_starting_y_qty']), 21, 41)
            records.append({'DroppedWeaponAsset': 'DroppedWeaponAsset', 'id': f"T{turn}EOT-D{owner}", 'kind': 'oil', 'name': 'oil.bmp',
                            'deployed_by': owner, 'created': f"T{turn}P5", 'width_px': 21, 'length_px': 41,
                            'local_starting_x_qty': x, 'local_starting_y_qty': y, 'orientation': car.get('orientation', 0)})
            write_snapshot(path, rec, wrapped)
            log.append(f"{owner}'s seized engine leaves an oil slick")
    try:                                               # pedestrians standing in flaming oil take 1 point (pedestrians.py)
        import pedestrians

        def member_of(ped):
            pth = paths.get(ped.get('owner'))
            prec, pwr = read_snapshot(pth) if pth else (None, None)
            m = pedestrians.crew_member(prec, ped.get('crew_id')) if prec else None
            return (m, lambda: write_snapshot(pth, prec, pwr)) if m is not None else None
        events += pedestrians.end_of_turn(records, member_of, turn, rng)
        for owner, car, _rec in exploded:              # an explosion: 1d to every pedestrian within 2"
            if car is None:
                continue
            cx = float(car['local_starting_x_qty']) + 10.5 / 40
            cy = float(car['local_starting_y_qty']) + 20.5 / 40
            for ped in pedestrians.all_peds(records):
                if ped.get('condition') == 'dead' or ((float(ped['x']) - cx) ** 2 + (float(ped['y']) - cy) ** 2) ** 0.5 > 2.0:
                    continue
                got = member_of(ped)
                if not got:
                    continue
                d = rng.randint(1, 6)
                armor, taken = pedestrians.damage(got[0], d, 'gunfire')
                pedestrians.refresh(ped, got[0])
                got[1]()
                events.append({'kind': 'explosion', 'rolls': [d], 'between': [owner, ped['owner']], 'damage': d,
                               'caption': f"{owner} explodes: {d} damage to {ped['owner']}'s {ped['title']} on foot - "
                                          + pedestrians.describe_damage(ped['title'], armor, taken, got[0])})
    except Exception as err:
        print(f"[EOT ERROR] pedestrians: {err}")
    for line in log:
        print(f"[EOT] {line}")
    if not events:
        return None
    dice = []
    for ev in events:
        rolls = ev.get('rolls') or []
        dice.append(dict({'expression': f"{len(rolls)}d6", 'count': len(rolls), 'modifier': 0, 'total': sum(rolls), 'damage': 0},
                         **ev, id=f"T{turn}EOT-E{len(dice) + 1}"))
    for d in dice:
        print(f"[DICE] {d['id']}: {d['caption']}")
    return {'EndOfTurnRecord': 'EndOfTurnRecord', 'turn': turn, 'log': log, 'dice': dice}

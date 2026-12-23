"""
walkaround.py - the "Walkaround" text of a design, the same lines the Designer prints on the PDF record sheet
(draw_walkarounds in the Designer), worked out from a saved design file (the dict in uploads/designs/<name>.txt).

    lines = walkaround_lines(design)      # ['Sedan, Electric Engine, Crew: 1', 'Tire Count: 4', ...]
    text  = walkaround_text(design)       # the same, one line each

The Designer's own field names map onto the saved design like this:
    Body                      self.selected_body
    Engine_Type               from self.selected_engine ('Large Electric Power Plant' -> 'Electric', otherwise 'Gas')
    driver_gunner / passenger self.crew_title_N (a 'Passenger' title counts as a passenger, any other title as crew)
    front/rear_tire_qty       self.var_front_tire_qty, self.var_rear_tire_qty
    spoiler/airdam, ramplate, wheelhubs, wheel guards, bumper spikes
                              the quantities of the matching accessories (self.selected_accessory_N, self.accessory_N_qty)
    weapon_type/facing/qty    self.selected_weapon_alt_N (the weapon category), self.weapon_armor_facing_N, self.var_sub_weapon_N_qty
    pe_name / pe_qty          self.pe_selection_N, self.pe_qty_N
"""


def _int(v, default=0):
    try:
        return int(float(str(v).strip()))
    except (TypeError, ValueError):
        return default


def _engine_type(design):
    name = str(design.get('self.selected_engine') or '')
    if not name:
        return ''
    return 'Electric' if 'electric' in name.lower() else 'Gas'


def _accessory_count(design, *words):
    """Total quantity of the accessories whose name contains any of `words` (case ignored)."""
    total = 0
    for k in range(40):
        name = str(design.get(f'self.selected_accessory_{k}') or '').lower()
        if name and any(w in name for w in words):
            total += _int(design.get(f'self.accessory_{k}_qty'), 1)
    return total


def walkaround_lines(design, keep_blank=False):
    """The Walkaround lines for a saved design dict, in the PDF's order. The PDF prints the two accessory lines even when
    they are empty; keep_blank=True keeps them as '' so the line count matches the sheet, otherwise they are left out."""
    d = design or {}
    lines = []

    # Line 1: body, engine, crew
    titles = [str(d.get(f'self.crew_title_{c}') or '').strip() for c in range(12)]
    titles = [t for t in titles if t]
    pass_count = sum(1 for t in titles if t.lower().startswith('passenger'))
    crew_count = len(titles) - pass_count
    lines.append(f"{d.get('self.selected_body', '')}, {_engine_type(d)} Engine, Crew: {crew_count}")

    # Line 2: passengers (rare) and tires
    tire_count = _int(d.get('self.var_front_tire_qty')) + _int(d.get('self.var_rear_tire_qty'))
    lines.append((f'Pass: {pass_count}, ' if pass_count > 0 else '') + f'Tire Count: {tire_count}')

    # Lines 3 and 4: body accessories
    spoiler = _accessory_count(d, 'spoiler', 'airdam')
    ramplate = _accessory_count(d, 'ramplate')
    wheelhub = _accessory_count(d, 'wheelhub')
    wheelguard = _accessory_count(d, 'wheelguard', 'wheel guard')
    spikes = _accessory_count(d, 'bumper spike')
    line3 = ', '.join(p for p in (f'Spoiler/airdam: {spoiler}' if spoiler else '', f'Ramplate: {ramplate}' if ramplate else '') if p)
    line4 = ', '.join(p for p in (f'Wheelhubs: {wheelhub}' if wheelhub else '', f'Wheel guards: {wheelguard}' if wheelguard else '',
                                  f'Bumper spikes: {spikes}' if spikes else '') if p)
    for line in (line3, line4):
        if line or keep_blank:
            lines.append(line)

    # Weapons: quantity, category, facing
    for g in range(40):
        kind = str(d.get(f'self.selected_weapon_alt_{g}') or '').title()
        if not kind or kind == 'Weapon':
            continue
        lines.append(f"{d.get(f'self.var_sub_weapon_{g}_qty', '')} {kind} {d.get(f'self.weapon_armor_facing_{g}', '')}".rstrip())

    # Personal equipment
    for k in range(30):
        name = str(d.get(f'self.pe_selection_{k}') or '')
        qty = d.get(f'self.pe_qty_{k}', '')
        if name and str(qty).strip() not in ('', '0'):
            lines.append(f'{qty} {name}')
    return lines


def walkaround_text(design, keep_blank=False):
    return '\n'.join(walkaround_lines(design, keep_blank))

class CombatModifiersEngine:
    """
    Evaluates multi-tiered Car Wars Targeting Modifier matrices, manages
    speed-band velocity calculations, and handles specific hit components.
    """

    @staticmethod
    def calculate_range_modifier(distance_inches: float) -> int:
        """Point Blank (< 1"): +4. Long Range: -1 for every full 4\"."""
        if distance_inches < 1.0:
            return 4
        if distance_inches >= 4.0:
            return -int(distance_inches // 4)
        return 0

    # ── Movement (rulebook p.39, Targeting Modifiers Table) ──────────────────────────────────────────────
    # The target's speed band gives the modifier, but the speed that is looked up depends on the arcs:
    #
    #   Firer is in target's |  Target in firer's FRONT arc | ... BACK arc           | ... SIDE arc
    #   ---------------------+------------------------------+-----------------------+---------------------------
    #   FRONT arc            |  1/2 target speed            | 1/2 (T speed-F speed) | 1/2 target speed
    #   BACK arc             |  1/2 (T speed-F speed)       | 1/2 target speed      | 1/2 target speed
    #   SIDE arc             |  target speed                | target speed          | T speed-F speed, or the
    #                        |                              |                       | target speed if the cars
    #                        |                              |                       | are moving towards each other
    #
    # "If a vehicle is in more than one arc, rule in the defender's favor": a car within ARC_TOLERANCE_DEG of an arc
    # boundary counts as in both arcs, and the worse modifier for the firer is used.
    # Also: target not moving +1, firer not moving +1; a car is -1 to hit from its front or rear.
    ARC_TOLERANCE_DEG = 1.0

    @staticmethod
    def speed_band_modifier(speed: float) -> int:
        """Target moving 30-37.5 mph: -1, 40-47.5: -2, 50-57.5: -3, 60-67.5: -4, 70-77.5: -5, 80 or faster: -6; slower: 0."""
        s = abs(float(speed))
        if s < 30.0:
            return 0
        return -min(6, 1 + int((s - 30.0) // 10.0))

    @classmethod
    def arcs_of(cls, from_xy, heading_deg: float, to_xy) -> set:
        """Which of a car's arcs ('Front', 'Back', 'Side') a point is in, seen from the car's centre. The same arcs as
        CombatGeometryEngine.determine_relative_arc (front and back 60 degrees wide, each side 120); a point within
        ARC_TOLERANCE_DEG of a boundary is in both arcs."""
        import math
        dx, dy = to_xy[0] - from_xy[0], to_xy[1] - from_xy[1]
        rel = (math.degrees(math.atan2(dx, -dy)) - float(heading_deg)) % 360.0      # compass: 0 = dead ahead, clockwise
        arcs = set()
        for a in (rel - cls.ARC_TOLERANCE_DEG, rel, rel + cls.ARC_TOLERANCE_DEG):
            a %= 360.0
            if a <= 30.0 or a >= 330.0:
                arcs.add('Front')
            elif 150.0 <= a <= 210.0:
                arcs.add('Back')
            else:
                arcs.add('Side')
        return arcs

    @staticmethod
    def effective_target_speed(firer_in_target_arc: str, target_in_firer_arc: str, t_speed: float, f_speed: float,
                               closing: bool) -> float:
        """The speed the speed band is looked up at, from the arcs table above (speeds as sizes, mph)."""
        t, f = abs(float(t_speed)), abs(float(f_speed))
        if firer_in_target_arc == 'Side':
            if target_in_firer_arc == 'Side' and not closing:
                return abs(t - f)
            return t
        if firer_in_target_arc == 'Front' and target_in_firer_arc == 'Back':
            return abs(t - f) / 2.0
        if firer_in_target_arc == 'Back' and target_in_firer_arc == 'Front':
            return abs(t - f) / 2.0
        return t / 2.0

    @classmethod
    def movement_modifiers(cls, attacker: dict, defender: dict) -> list:
        """The movement and facing modifiers for a shot, from the two cars' newest CarPositions (position, orientation,
        current_speed). Returns [(why, modifier), ...]; sum the second items for the total."""
        import math
        from collision import HALF_W, HALF_H, GRID

        def centre(car):                                   # CarPosition x/y is the top-left of the unrotated box
            return (float(car['local_starting_x_qty']) + HALF_W / GRID, float(car['local_starting_y_qty']) + HALF_H / GRID)

        def velocity(car):
            v, h = float(car.get('current_speed', 0) or 0), math.radians(float(car.get('orientation', 0) or 0))
            return v * math.sin(h), -v * math.cos(h)

        f_xy, t_xy = centre(attacker), centre(defender)
        f_h, t_h = float(attacker.get('orientation', 0) or 0), float(defender.get('orientation', 0) or 0)
        f_speed, t_speed = abs(float(attacker.get('current_speed', 0) or 0)), abs(float(defender.get('current_speed', 0) or 0))
        firer_arcs = cls.arcs_of(t_xy, t_h, f_xy)          # where the FIRER is, seen from the target
        target_arcs = cls.arcs_of(f_xy, f_h, t_xy)         # where the TARGET is, seen from the firer

        parts = []
        if t_speed == 0:
            parts.append(('target not moving', 1))
        if f_speed == 0:
            parts.append(('firer not moving', 1))
        if t_speed > 0:
            (fvx, fvy), (tvx, tvy) = velocity(attacker), velocity(defender)
            rx, ry = t_xy[0] - f_xy[0], t_xy[1] - f_xy[1]
            closing = rx * (tvx - fvx) + ry * (tvy - fvy) < 0     # the gap between the cars is shrinking
            worst = None
            for fa in sorted(firer_arcs):
                for ta in sorted(target_arcs):
                    eff = cls.effective_target_speed(fa, ta, t_speed, f_speed, closing)
                    mod = cls.speed_band_modifier(eff)
                    if worst is None or mod < worst[0]:
                        worst = (mod, eff, fa, ta)
            mod, eff, fa, ta = worst
            parts.append((f"target speed {t_speed:g} mph, counted as {eff:g} "
                          f"(firer in target's {fa} arc, target in firer's {ta} arc{', closing' if closing and fa == ta == 'Side' else ''})", mod))
        # target size (a car -1 from its front or rear, compacts, cycles, trikes) is added by the caller from the target's design:
        # vehicle.size_modifiers(target snapshot, firer_arcs_of(attacker, defender))
        return parts

    @classmethod
    def firer_arcs_of(cls, attacker: dict, defender: dict) -> set:
        """The target's arcs ('Front', 'Back', 'Side') the firer is in, from the two CarPositions."""
        from collision import HALF_W, HALF_H, GRID

        def centre(car):
            return (float(car['local_starting_x_qty']) + HALF_W / GRID, float(car['local_starting_y_qty']) + HALF_H / GRID)
        return cls.arcs_of(centre(defender), float(defender.get('orientation', 0) or 0), centre(attacker))

    @classmethod
    def evaluate_attack_modifiers(cls, attacker: dict, defender: dict, 
                                  weapon: dict, specific_target: str = "Chassis",
                                  distance: float = 2.0, visibility: str = "Clear",
                                  sustained_count: int = 0) -> int:
        """Sums up the total targeting modifiers for the combat sequence."""
        total = 0
        
        # Base Gunner Skill
        total += int(attacker.get('gunner_skill_level', 0))
        total += cls.calculate_range_modifier(distance)
        
        # Chassis Target Size Profiles
        v_size = defender.get('vehicle_size_class', 'Car')
        if v_size in ['Compact', 'Subcompact']: total -= 1
        elif v_size == 'Motorcycle': total -= 2
        
        # Target facings for standard cars
        if v_size == 'Car' and specific_target == "Chassis":
            # Passively tracks -1 from front/back face targeting implicitly handled by arcs later
            pass

        # Specific Targets
        if specific_target == "Tire": total -= 3
        elif specific_target == "Turret": total -= 2
        elif specific_target == "Pedestrian": total -= 3
        elif specific_target == "Ground": total += 4
        
        # Visibility Layers
        if visibility == "Rain": total -= 2
        elif visibility in ["Heavy Rain", "Fog", "Night"]: total -= 3
        
        # Unstable Turn Maneuver Penalties (from the current turn phase)
        mode = attacker.get('active_driving_mode', 'STABLE')
        if mode in ['SKID_TRIVIAL', 'FISHTAIL_MINOR']: total -= 3
        elif mode in ['SKID_MINOR', 'SKID_MODERATE', 'FISHTAIL_MAJOR']: total -= 6
        
        if attacker.get('performed_maneuver_this_phase', False):
            total -= int(attacker.get('last_maneuver_difficulty', 0))
            
        # Sustained Firing Loops
        if sustained_count == 1: total += 1
        elif sustained_count >= 2: total += 2
            
        return total

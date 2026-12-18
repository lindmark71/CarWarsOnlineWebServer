"""
maneuvers.py - the driver's maneuvers (rulebook pp.9-11) as move codes, paths and difficulties.

Codes (what the page sends; collision.maneuver_pose draws the path from the spec):
    STR, HALF               straight ahead 1" / 1/2" (D0)
    D<n>L, D<n>R            bend of n x 15 degrees, D<n>
    DFL, DFR                drift: 1" forward and 1/4" to the side, same facing (D1)
    SDL, SDR                steep drift: 1" forward and 1/2" to the side (D3)
    SW<n>L, SW<n>R          swerve: a 1/4" drift the OTHER way, then a bend of n x 15 degrees with no further forward movement
                            (D of the bend + 1)
    <bend or swerve>+K<k>   controlled skid of k/4" (k 1-4) after the bend or swerve: +D<k>; on the car's next move it slides k/4"
                            the way it was going before the maneuver, keeping its new facing, then straight ahead for the rest.
                            Aimed fire -1 / -3 / -6 / none for the rest of the turn; -0 / 5 / 5 / 10 mph (applied at once);
                            0 / 0 / 1 / 2 points to each tire after the skid
    BLL, BLR                bootlegger reverse (D7; only from 20-35 mph, not cycles): this move turns 90 degrees while sliding 1";
                            the next move turns another 90 degrees and stops, facing the way it came. Each tire takes 1 point.
                            No aimed fire for the rest of the turn.
    TSL, TSR                T-stop: turn 90 degrees and slide 1"; then it skids sideways until it stops, slowing 20 mph per inch.
                            D1 per 10 mph of speed to lose (all of it), +1 to a Crash Table roll per 20 mph; each tire 1 point per
                            full 20 mph lost; no aimed fire. Only vehicles that may bootleg.
    PV<n>L, PV<n>R          pivot (5 mph only; uses the half move): 1/4" straight, then turn n x 15 degrees about a rear corner (D0)
In reverse (snapshot 'reverse': True) every code is driven backwards ('REV~' in the spec) and its D is one higher.
"""
import math
import re

QUARTER = 10.0          # px in 1/4"
SKID = {1: {'fire': -1, 'decel': 0, 'tire': 0}, 2: {'fire': -3, 'decel': 5, 'tire': 0},
        3: {'fire': -6, 'decel': 5, 'tire': 1}, 4: {'fire': None, 'decel': 10, 'tire': 2}}     # fire None: no aimed fire
BOOTLEGGER_D = 7
BOOTLEGGER_SPEEDS = (20, 35)
TSTOP_DECEL_PER_INCH = 20


def parse(code):
    """{'kind', 'n', 'dir' (+1 right / -1 left), 'skid' (0-4), 'base'} or None for an unknown code."""
    c = str(code or '').strip().upper()
    skid = 0
    m = re.fullmatch(r'(.+)\+K([1-4])', c)
    if m:
        c, skid = m.group(1), int(m.group(2))
    side = lambda ch: 1 if ch == 'R' else -1
    out = None
    if c in ('STR', 'HALF'):
        out = {'kind': c.lower(), 'n': 0, 'dir': 0}
    elif re.fullmatch(r'D([1-6])([LR])', c):
        mm = re.fullmatch(r'D([1-6])([LR])', c)
        out = {'kind': 'bend', 'n': int(mm.group(1)), 'dir': side(mm.group(2))}
    elif re.fullmatch(r'(DF|SD)([LR])', c):
        mm = re.fullmatch(r'(DF|SD)([LR])', c)
        out = {'kind': 'drift' if mm.group(1) == 'DF' else 'steep', 'n': 0, 'dir': side(mm.group(2))}
    elif re.fullmatch(r'SW([1-6])([LR])', c):
        mm = re.fullmatch(r'SW([1-6])([LR])', c)
        out = {'kind': 'swerve', 'n': int(mm.group(1)), 'dir': side(mm.group(2))}
    elif re.fullmatch(r'(BL|TS)([LR])', c):
        mm = re.fullmatch(r'(BL|TS)([LR])', c)
        out = {'kind': 'bootlegger' if mm.group(1) == 'BL' else 'tstop', 'n': 0, 'dir': side(mm.group(2))}
    elif re.fullmatch(r'PV(\d{1,2})([LR])', c):
        mm = re.fullmatch(r'PV(\d{1,2})([LR])', c)
        if 1 <= int(mm.group(1)) <= 12:
            out = {'kind': 'pivot', 'n': int(mm.group(1)), 'dir': side(mm.group(2))}
    if out is None:
        return None
    if skid and out['kind'] not in ('bend', 'swerve'):
        return None
    out.update(skid=skid, base=c)
    return out


def is_half(code):
    """Whether this code uses the half move (1/2"): HALF, and a pivot."""
    p = parse(code)
    return bool(p) and p['kind'] in ('half', 'pivot')


def is_plain(code):
    """The codes the old movement code already knew (straight ahead and plain bends)."""
    p = parse(code)
    return bool(p) and p['kind'] in ('str', 'half', 'bend') and not p['skid']


def spec(code, reverse=False):
    """The collision.maneuver_pose spec for this code's own move (not the skid that follows a controlled skid)."""
    p = parse(code)
    if p is None:
        return str(code)
    k, n, d = p['kind'], p['n'], p['dir']
    if k == 'str':
        s = 'STR'
    elif k == 'half':
        s = 'HALF'
    elif k == 'bend':
        s = f"D{n}{'R' if d > 0 else 'L'}"
    elif k == 'drift':
        s = f"DRIFT:{d * QUARTER:g}"
    elif k == 'steep':
        s = f"DRIFT:{d * 2 * QUARTER:g}"
    elif k == 'swerve':
        s = f"DRIFT:{-d * QUARTER:g}|ROT:{d * 15 * n:g}"
    elif k == 'bootlegger':
        s = f"SPIN:{d * 90}:40"
    elif k == 'tstop':
        s = f"SPIN:{d * 90}:40"
    else:                                   # pivot
        s = f"FWD:{QUARTER:g}|ROT:{d * 15 * n:g}"
    if reverse:
        s = '|'.join(f"REV~{part}" for part in s.split('|'))
    return s


def difficulty(code, speed=0, reverse=False):
    """The D of the maneuver (with a controlled skid's +D). 0 for straight ahead and a pivot."""
    p = parse(code)
    if p is None:
        return 0
    k = p['kind']
    d = {'str': 0, 'half': 0, 'pivot': 0, 'bend': p['n'], 'drift': 1, 'steep': 3, 'swerve': p['n'] + 1,
         'bootlegger': BOOTLEGGER_D, 'tstop': int(math.ceil(abs(int(speed or 0)) / 10.0))}[k]
    d += p['skid']
    if reverse and d > 0:
        d += 1
    return d


def legal(code, record, speed, can_bootleg=True):
    """None, or why the car may not make this maneuver now. record: the snapshot; speed: its speed this turn."""
    p = parse(code)
    if p is None:
        return f"Unknown maneuver {code!r}."
    sp = abs(int(speed or 0))
    k = p['kind']
    if k == 'pivot' and sp != 5:
        return 'A pivot can only be made at 5 mph.'
    if k == 'bootlegger':
        if not can_bootleg:
            return 'Cycles cannot try a bootlegger reverse.'
        if not (BOOTLEGGER_SPEEDS[0] <= sp <= BOOTLEGGER_SPEEDS[1]):
            return 'A bootlegger reverse needs a speed between 20 and 35 mph.'
        if (record or {}).get('reverse'):
            return 'A bootlegger reverse cannot be made in reverse.'
    if k == 'tstop' and not can_bootleg:
        return 'Only vehicles that can bootleg can T-stop.'
    if k == 'tstop' and sp <= 0:
        return 'The car is not moving.'
    return None

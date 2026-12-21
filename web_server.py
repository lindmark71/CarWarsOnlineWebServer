#pylint: disable=broad-exception-caught
#pylint: disable=inconsistent-return-statements
#pylint: disable=invalid-name
#pylint: disable=line-too-long
#pylint: disable=missing-function-docstring
#pylint: disable=missing-module-docstring
#pylint: disable=protected-access
#pylint: disable=redefined-outer-name
#pylint: disable=too-many-arguments
#pylint: disable=too-many-branches
#pylint: disable=too-many-lines
#pylint: disable=too-many-locals
#pylint: disable=too-many-nested-blocks
#pylint: disable=too-many-positional-arguments
#pylint: disable=too-many-return-statements
#pylint: disable=too-many-statements
#pylint: disable=unbalanced-tuple-unpacking
#pylint: disable=undefined-variable
#pylint: disable=unused-argument
#pylint: disable=unused-import

import os
import re
import ast
import math
import json
import base64
import shutil
import traceback
import urllib.parse
from datetime import datetime, timedelta  # <-- Ensure this is imported at the top of the file
from functools import wraps
from io import BytesIO
import secrets
import random
import bcrypt
from flask import send_file, jsonify, Flask, render_template, request, redirect, session
from werkzeug.utils import secure_filename
from PIL import Image
from twilio.rest import Client
from map_renderer import MapRenderer  # Ensure MapRenderer is imported
import database as db
from game_engine import GameEngine
from game_tables import resolve_control_check, get_speed_control, SPEED_CONTROL, CONTROL_TABLE, CONTROL_COLUMNS, build_movement_queue, build_combat_queue
from collision import car_footprint, find_wall_collisions, resolve_move, apply_speed_changes, dm_from_weight, new_collisions_only
from damage import collision_damage_orders, ramplate_working, build_damage_state, has_ramplate, front_armor_allocated as damage_rules_front
from damage_io import record_side_events, apply_damage_orders, read_snapshot, write_snapshot
from walkaround import walkaround_lines
from debris import counters_for_tally, counters_in
import debris as debris_module
from placement import project_destination
from gunfire import weapon_info, resolve_gunfire_shot
from road_hazards import road_hazards_for_move, pushed_path, move_path
import dropped
import maneuvers
import conditions
import heights
import pedestrians
from handling import handling_event, hazard_for_gunfire, roll_reflexes, braking_event, crew_status_event, maneuver_extra_difficulty
import handling as handling_rules
import vehicle
import designer_web
import crash_motion
import fire
from collision import maneuver_pose, GRID as MAP_GRID, HALF_W as CAR_HALF_W, HALF_H as CAR_HALF_H
import threading
import contextlib
import time
from phase_manager import PhaseProgressionManager
from combat_geometry import CombatGeometryEngine
from combat_modifiers import CombatModifiersEngine


app = Flask(__name__)

# ── Secret Key ────────────────────────────────────────────────────────────────

# Every file and folder is found from this file's own folder, not from wherever the server was started (a hosted server, such as
# PythonAnywhere's, starts the app from another folder)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SECRET_KEY_FILE = os.path.join(BASE_DIR, 'secret_key.txt')
# ── SET THIS GLOBALLY: Dictates how long permanent sessions last ──
app.permanent_session_lifetime = timedelta(days=31)

def load_or_create_secret_key():
    if os.path.exists(SECRET_KEY_FILE):
        with open(SECRET_KEY_FILE, 'r', encoding='utf-8') as f:
            return f.read().strip()
    key = secrets.token_hex(32)
    with open(SECRET_KEY_FILE, 'w', encoding='utf-8') as f:
        f.write(key)
    return key

app.secret_key = load_or_create_secret_key()

# ── Folder Setup ──────────────────────────────────────────────────────────────

CREDENTIALS_FILE     = os.path.join(BASE_DIR, 'credentials.json')
UPLOAD_FOLDER_MAP    = os.path.join(BASE_DIR, 'uploads', 'maps')
UPLOAD_FOLDER_DESIGN = os.path.join(BASE_DIR, 'uploads', 'designs')
GAME_FOLDER          = os.path.join(BASE_DIR, 'games')

# ── DRIVING PREVIEWS ──
# Keys are 'game_id-username', each holding that player's staged ProposedCarPosition dict.
# Kept as one small JSON file per key (not in memory) so every worker process of a hosted
# server (PythonAnywhere runs several) sees the same preview the player was shown.
PREVIEW_FOLDER = os.path.join(BASE_DIR, 'previews')

class PreviewStore:
    """A dict-like store of staged previews, one file each in PREVIEW_FOLDER."""
    def __init__(self, folder):
        self.folder = folder
        os.makedirs(folder, exist_ok=True)

    def _path(self, key):
        return os.path.join(self.folder, urllib.parse.quote(str(key), safe='') + '.json')

    def get(self, key, default=None):
        try:
            with open(self._path(key), 'r', encoding='utf-8') as f:
                return json.load(f)
        except (OSError, ValueError):
            return default

    def __setitem__(self, key, value):
        path = self._path(key)
        tmp = f"{path}.{os.getpid()}.tmp"
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(value, f, default=str)
        os.replace(tmp, path)                     # whole file or nothing: a reader never sees half

    def pop(self, key, default=None):
        value = self.get(key, default)
        try:
            os.remove(self._path(key))
        except OSError:
            pass
        return value

    def items(self):
        out = []
        for name in sorted(os.listdir(self.folder)):
            if name.endswith('.json'):
                key = urllib.parse.unquote(name[:-5])
                value = self.get(key)
                if value is not None:
                    out.append((key, value))
        return out

ACTIVE_PREVIEWS = PreviewStore(PREVIEW_FOLDER)
HALF_ONLY_MESSAGE = 'Only a 1/2 move is allowed with the movement you have left this phase.'
NO_HALF_MESSAGE = 'There is no 1/2 move left in this phase.'


os.makedirs(UPLOAD_FOLDER_MAP,    exist_ok=True)
os.makedirs(UPLOAD_FOLDER_DESIGN, exist_ok=True)
os.makedirs(GAME_FOLDER,          exist_ok=True)

# ── Twilio SMS Setup ──────────────────────────────────────────────────────────
#
# STEP 1: Create a free Twilio account at https://www.twilio.com/try-twilio
# STEP 2: From https://console.twilio.com note your Account SID, Auth Token,
#         and assigned phone number.
# STEP 3: pip install twilio
# STEP 4: Replace the placeholder values below.
#
TWILIO_ACCOUNT_SID = 'ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'   # ← replace
TWILIO_AUTH_TOKEN  = 'your_auth_token'                      # ← replace
TWILIO_FROM_NUMBER = '+12015551234'                         # ← replace

def game_dir_path(game_id: str) -> str:
    """Returns the path to a game's dedicated file directory."""
    return os.path.join(GAME_FOLDER, game_id)

def send_sms(to_number: str, message: str) -> bool:
    if not to_number:
        return False
    if TWILIO_ACCOUNT_SID.startswith('ACx'):
        print('Twilio not configured — SMS skipped.')
        return False
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        msg    = client.messages.create(
            body  = message,
            from_ = TWILIO_FROM_NUMBER,
            to    = to_number
        )
        print(f'SMS sent to {to_number}. SID: {msg.sid}')
        return True
    except ImportError:
        print('Twilio not installed. Run: pip install twilio')
        return False
    except Exception as e:
        print(f'SMS send failed: {e}')
        return False

def normalize_phone(phone: str) -> str:
    if not phone:
        return ''
    cleaned = re.sub(r'[^\d+]', '', phone.strip())
    if re.match(r'^\+\d{7,15}$', cleaned):
        return cleaned
    return ''

def get_user_phone(username: str) -> str:
    credentials = load_credentials()
    user = credentials.get(username, {})
    if isinstance(user, dict):
        return user.get('phone', '')
    return ''

# ── Credentials Helpers ───────────────────────────────────────────────────────

def load_credentials():
    if not os.path.exists(CREDENTIALS_FILE):
        return {}
    with open(CREDENTIALS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_credentials(credentials):
    with open(CREDENTIALS_FILE, 'w', encoding='utf-8') as f:
        json.dump(credentials, f, indent=2)

def check_credentials(username, password):
    if not os.path.exists(CREDENTIALS_FILE):
        return False
    credentials = load_credentials()
    if username not in credentials:
        return False
    stored = credentials[username]
    stored_hash = stored['password'].encode('utf-8') if isinstance(stored, dict) else stored.encode('utf-8')
    return bcrypt.checkpw(password.encode('utf-8'), stored_hash)

def email_already_registered(email: str) -> bool:
    credentials = load_credentials()
    email_lower = email.lower().strip()
    for data in credentials.values():
        if isinstance(data, dict):
            if data.get('email', '').lower().strip() == email_lower:
                return True
    return False

def phone_already_registered(phone: str) -> bool:
    if not phone:
        return False
    credentials = load_credentials()
    normalized  = normalize_phone(phone)
    if not normalized:
        return False
    for data in credentials.values():
        if isinstance(data, dict):
            if data.get('phone', '') == normalized:
                return True
    return False

# ── Login Required Decorator ──────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return jsonify({'error': 'Not logged in'}), 401
        return f(*args, **kwargs)
    return decorated_function

# ── Admin Required Decorator ──────────────────────────────────────────────────

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('username') != 'admin':
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

# ── Design File Helpers ───────────────────────────────────────────────────────

def extract_total_cost(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        data = ast.literal_eval(content)
        if isinstance(data, list) and len(data) > 0:
            return data[0].get('total_cost', None)
        return None
    except Exception as e:
        print(f'Error parsing design file: {e}')
        return None

def get_division_prefix(total_cost):
    cost     = int(total_cost)
    division = math.ceil(cost / 5000) * 5000
    return f"{division // 1000}K_"

# ── Game File Helpers ─────────────────────────────────────────────────────────

def sanitize_name_for_filename(name: str) -> str:
    """Strip everything except alphanumerics so game names are safe in filenames."""
    return re.sub(r'[^a-zA-Z0-9]', '', name)

def create_t1p0_file2(game_id: str, game_name: str, map_filename: str) -> str:
    """
    Copy the map file into GAME_FOLDER as the T1P0 game file.
    Returns the new filename on success, empty string on failure.
    Convention: <game_id><sanitized_name>T1P0.txt
    """
    map_path = os.path.join(UPLOAD_FOLDER_MAP, map_filename)
    if not os.path.exists(map_path):
        print(f'Map file not found: {map_path}')
        return ''
    safe_name = sanitize_name_for_filename(game_name)
    t1p0_name = f'{game_id}{safe_name}T1P0.txt'
    t1p0_path = os.path.join(GAME_FOLDER, t1p0_name)
    try:
        shutil.copy2(map_path, t1p0_path)
        print(f'T1P0 file created: {t1p0_path}')
        return t1p0_name
    except Exception as e:
        print(f'Error creating T1P0 file: {e}')
        return ''

def create_t1p0_file(game_id: str, game_name: str, map_filename: str) -> str:
    """
    Create the game's dedicated directory and copy the map file into it as T1P0.txt.
    Returns the new filename on success ('T1P0.txt'), empty string on failure.
    """
    map_path = os.path.join(UPLOAD_FOLDER_MAP, map_filename)
    if not os.path.exists(map_path):
        print(f'Map file not found: {map_path}')
        return ''

    game_dir = game_dir_path(game_id)
    os.makedirs(game_dir, exist_ok=True)

    t1p0_name = 'T1P0.txt'
    t1p0_path = os.path.join(game_dir, t1p0_name)
    try:
        shutil.copy2(map_path, t1p0_path)
        print(f'T1P0 file created: {t1p0_path}')
        return t1p0_name
    except Exception as e:
        print(f'Error creating T1P0 file: {e}')
        return ''

def find_t1p0_path2(game_id: str, game_name: str) -> str:
    """
    Construct the full path to the T1P0 file for a game.
    Returns empty string if the file does not exist.
    """
    safe_name = sanitize_name_for_filename(game_name)
    filename  = f'{game_id}{safe_name}T1P0.txt'
    filepath  = os.path.join(GAME_FOLDER, filename)
    return filepath if os.path.exists(filepath) else ''

def find_t1p0_path(game_id: str, game_name: str) -> str:
    """
    Construct the full path to the T1P0 file for a game.
    Returns empty string if the file does not exist.
    """
    filepath = os.path.join(game_dir_path(game_id), 'T1P0.txt')
    return filepath if os.path.exists(filepath) else ''

def read_game_file(filepath: str) -> list:
    """
    Read a game file where each line is a Python dict literal.
    Returns a list of dicts, one per line.
    Skips blank lines and lines that cannot be parsed.
    """
    result = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                entry = ast.literal_eval(line)
                if isinstance(entry, dict):
                    result.append(entry)
            except Exception as e:
                print(f'Skipping unparseable line in {filepath}: {e}')
    except Exception as e:
        print(f'Error reading game file {filepath}: {e}')
    return result

def write_game_file(filepath: str, data: list) -> bool:
    """
    Write a list of dicts back to a game file,
    one dict per line, matching the format map_designer.py produces.
    """
    n = sum(1 for e in data if isinstance(e, dict) and e.get('MovementQueue') == 'MovementQueue')
    if n > 1:
        print(f"[DUPLICATE QUEUE] {n} MovementQueue entries going into {filepath}")
        traceback.print_stack(limit=6)
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            for entry in data:
                f.write(str(entry) + '\n')
        return True
    except Exception as e:
        print(f'Error writing game file {filepath}: {e}')
        return False

def add_car_position_to_file(filepath: str, position_number: int, car_image_name: str,
                             owner_username: str, initial_velocity: int = 0, design: str = None) -> bool:
    """
    Locates the matching StartingPosition marker and appends a structured CarPosition 
    object record, mapping true top speed metrics straight to T1P0 game files.
    """
    data = read_game_file(filepath)
    if not data:
        return False

    starting = None
    for entry in data:
        if (entry.get('StartingPosition') == 'StartingPosition' and
            int(entry.get('position_number', -1)) == position_number):
            starting = entry
            break

    if starting is None:
        print(f'No StartingPosition asset marker found for configuration index: {position_number}')
        return False

    # ── READ COMPILING BLUEPRINT TEXT ATOM FOR ACCURATE TOP SPEED MATCHING ──
    true_top_speed = 90  # Unit test baseline fallback absolute floor target

    # Safely distill game_id context out of the central folder filename path strings
    base_filename = os.path.basename(filepath)
    game_id_match = re.match(r'^([a-f0-9\-]+)', base_filename)

    if game_id_match and design:
        game_id = game_id_match.group(1)
        # Target the specific vehicle text record file name convention used by your engine
        snapshot_filename = f"player_{position_number}_{design}"
        snapshot_path = os.path.join(game_dir_path(game_id), snapshot_filename)

        if os.path.exists(snapshot_path):
            try:
                car_spec_records = read_game_file(snapshot_path)
                if car_spec_records and len(car_spec_records) > 0:
                    # Isolate the main attribute dictionary profile data block node
                    car_profile = car_spec_records[0] if isinstance(car_spec_records, list) else car_spec_records
                    if isinstance(car_profile, dict) and 'top_speed' in car_profile:
                        # Extract the exact unit test property parameter ('90')
                        true_top_speed = int(car_profile['top_speed'])
                        print(f"[ENGINE INITIALIZATION SUCCESS] Found active vehicle profile spec. Syncing Top Speed: {true_top_speed} MPH.")
            except Exception as e:
                print(f"[PARSING ERROR] Unable to evaluate vehicle metadata parameters: {e}. Defaulting to 90.")

    # Build the tracking schema mapping to the data structure requirements
    car_entry = {
        'CarPosition': 'CarPosition',
        'player_number': position_number,
        'owner': owner_username,
        'local_starting_x_qty': starting['local_starting_x_qty'],
        'local_starting_y_qty': starting['local_starting_y_qty'],
        'current_speed': initial_velocity, 
        'top_speed': true_top_speed, # ── FIXED: Written accurately during join execution sequence! ──
        'heading': starting['orientation'],
        'orientation': starting['orientation'],
        'color': starting.get('color', 'blue'),
        'car_image_name': car_image_name
    }

    data.append(car_entry)
    return write_game_file(filepath, data)

def create_phase_file2(game_id: str, game_name: str,
                      source_filename: str,
                      new_phase_suffix: str) -> str:
    """
    Copy an existing game phase file to a new phase file.
    Both source and destination live in GAME_FOLDER.

    Args:
        game_id:          the game's UUID
        game_name:        the game's name (will be sanitized)
        source_filename:  the filename to copy FROM (e.g. '<id><name>T1P0.txt')
        new_phase_suffix: the phase suffix for the new file (e.g. 'T1P1M')

    Returns the new filename on success, empty string on failure.
    Convention: <game_id><sanitized_name><new_phase_suffix>.txt
    """
    source_path = os.path.join(GAME_FOLDER, source_filename)
    if not os.path.exists(source_path):
        print(f'Source game file not found: {source_path}')
        return ''

    safe_name  = sanitize_name_for_filename(game_name)
    new_name   = f'{game_id}{safe_name}{new_phase_suffix}.txt'
    new_path   = os.path.join(GAME_FOLDER, new_name)

    try:
        shutil.copy2(source_path, new_path)
        print(f'Phase file created: {new_path}')
        return new_name
    except Exception as e:
        print(f'Error creating phase file {new_name}: {e}')
        return ''

def create_phase_file(game_id: str, game_name: str,
                      source_filename: str,
                      new_phase_suffix: str) -> str:
    """
    Copy an existing game phase file to a new phase file, both within
    the game's dedicated directory.

    Args:
        game_id:          the game's UUID
        game_name:        unused now, kept for call-site compatibility
        source_filename:  bare filename to copy FROM (e.g. 'T1P0.txt')
        new_phase_suffix: bare filename suffix for the new file (e.g. 'T1P1M')

    Returns the new filename on success (e.g. 'T1P1M.txt'), empty string on failure.
    """
    game_dir = game_dir_path(game_id)
    source_path = os.path.join(game_dir, source_filename)
    if not os.path.exists(source_path):
        print(f'Source game file not found: {source_path}')
        return ''

    new_name = f'{new_phase_suffix}.txt'
    new_path = os.path.join(game_dir, new_name)

    try:
        shutil.copy2(source_path, new_path)
        print(f'Phase file created: {new_path}')
        return new_name
    except Exception as e:
        print(f'Error creating phase file {new_name}: {e}')
        return ''

# ── Auth Routes ───────────────────────────────────────────────────────────────

@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    # ── NEW: If a valid cookie session already exists, bypass the login page! ──
    if 'username' in session:
        return redirect('/game_screen')

    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if check_credentials(username, password):
            session.permanent = True  # Activates 31-day cookie rule
            session['username'] = username
            return render_template('client_screen.html', is_admin=username == 'admin')
        error = 'Invalid username or password. Please try again.'
    return render_template('login.html', error=error)

@app.route('/game_screen')
@login_required
def game_screen():
    username = session['username']
    return render_template('client_screen.html', is_admin=username == 'admin')

@app.route('/designer')
@login_required
def designer():
    """The web Car Designer (opened in its own tab by the Car Designer button on the main screen).
    The page is drawn from the desktop designer's own widgets: see designer_web.py."""
    return render_template('designer.html', username=session['username'])


# ── Web Car Designer API (designer_web.py runs python_designer.py; these routes connect it to the page) ──────────

DESIGN_PREFIX = re.compile(r'^\d+K_', re.IGNORECASE)


def designer_reply(sess, rebuilt=False, **extra):
    out = sess.render()
    cost = sess.total_cost()
    out['division_prefix'] = get_division_prefix(cost) if cost > 0 else ''   # the Save dialog previews the file name
    if rebuilt:
        out['notice'] = 'The designer was reloaded from your last change. If your last click did not take, please do it again.'
    out.update(extra)
    return jsonify(out), 200


def designer_save_name(raw_name):
    """A player's name for a design -> (base file name without division prefix, error)."""
    name = (raw_name or '').strip()
    if name.lower().endswith('.txt'):
        name = name[:-4]
    name = DESIGN_PREFIX.sub('', name)
    name = secure_filename(name)
    if not name:
        return None, 'Give the design a name (letters, numbers, dashes and underscores).'
    return name + '.txt', None


@app.route('/designer/api/state', methods=['GET'])
@login_required
def designer_state():
    sess, rebuilt = designer_web.get_session(session['username'], request.args.get('token'))
    return designer_reply(sess, rebuilt and bool(request.args.get('token')))


@app.route('/designer/api/event', methods=['POST'])
@login_required
def designer_event():
    data = request.get_json(silent=True) or {}
    sess, rebuilt = designer_web.get_session(session['username'], data.get('token'))
    if rebuilt:
        return designer_reply(sess, True)
    action = str(data.get('action', ''))
    if action == 'close':                                   # the X of a pop-up window
        err = sess.close_dialog(str(data.get('id', '')))
    else:
        err = sess.handle(str(data.get('id', '')), action, data.get('value'))
    designer_web.save_draft(sess)
    return designer_reply(sess, error=err)


@app.route('/designer/api/new', methods=['POST'])
@login_required
def designer_new():
    sess, _ = designer_web.get_session(session['username'])
    sess.new_design()
    designer_web.save_draft(sess)
    return designer_reply(sess)


@app.route('/designer/api/help/<item>', methods=['POST'])
@login_required
def designer_help(item):
    sess, _ = designer_web.get_session(session['username'])
    if item not in ('how', 'new', 'next', 'about'):
        return jsonify({'error': 'Unknown help item'}), 404
    sess.call_menu(item)
    return designer_reply(sess)


@app.route('/designer/api/designs', methods=['GET'])
@login_required
def designer_designs():
    """Designs this player may open: their own (saved back under the same name) and everyone's public ones (opened
    as a copy, saved under a new name)."""
    username = session['username']
    mine = {d['filename']: d for d in db.get_designs_by_owner(username)}
    out = []
    for name in visible_design_names(username):
        if not os.path.exists(os.path.join(UPLOAD_FOLDER_DESIGN, name)):
            continue
        d = mine.get(name)
        out.append({'filename': name, 'mine': bool(d), 'is_private': bool(d and d.get('is_private'))})
    out.sort(key=lambda d: (not d['mine'], d['filename'].lower()))
    return jsonify(out), 200


@app.route('/designer/api/open', methods=['POST'])
@login_required
def designer_open():
    username = session['username']
    name = os.path.basename(str((request.get_json(silent=True) or {}).get('filename', '')))
    if not name or name not in visible_design_names(username):
        return jsonify({'error': 'That design is not available.'}), 404
    try:
        with open(os.path.join(UPLOAD_FOLDER_DESIGN, name), encoding='utf-8') as f:
            text = f.read()
    except OSError:
        return jsonify({'error': 'That design file is missing.'}), 404
    sess, _ = designer_web.get_session(username)
    sess.load_text(text)
    row = db.get_design_by_filename(name)
    mine = bool(row and row.get('owner') == username)
    sess.filename = name if mine else ''                    # someone else's design opens as a copy
    sess.is_private = bool(mine and row.get('is_private'))
    designer_web.save_draft(sess)
    notice = '' if mine else f'{name} belongs to another player: it is open as a copy. Use Save As to keep it under your own name.'
    return designer_reply(sess, notice=notice)


@app.route('/designer/api/save', methods=['POST'])
@login_required
def designer_save():
    """Save the design into uploads/designs and the designs table, as Upload Design does: the file name gets the
    division prefix from the design's total cost (15K_, 20K_...)."""
    username = session['username']
    data = request.get_json(silent=True) or {}
    base, err = designer_save_name(data.get('name'))
    if err:
        return jsonify({'error': err}), 400
    is_private = bool(data.get('is_private'))
    overwrite = bool(data.get('overwrite'))
    sess, _ = designer_web.get_session(username)
    text = sess.record_text()
    try:
        record = ast.literal_eval(text.splitlines()[0])
        total_cost = int(float(str(record[0].get('total_cost', 0)).replace(',', '') or 0))
    except Exception:
        traceback.print_exc()
        return jsonify({'error': 'The design could not be read back. Nothing was saved.'}), 500
    if total_cost <= 0:
        return jsonify({'error': 'Choose a body (and the rest of the car) before saving: the design costs nothing yet.'}), 400
    filename = get_division_prefix(total_cost) + base
    path = os.path.join(UPLOAD_FOLDER_DESIGN, filename)
    row = db.get_design_by_filename(filename)
    if row and row.get('owner') != username and username != 'admin':
        return jsonify({'error': f'"{filename}" belongs to another player. Choose a different name.'}), 403
    if os.path.exists(path) and not overwrite:
        return jsonify({'error': 'file_exists', 'filename': filename,
                        'message': f'You already have a design named "{filename}". Replace it?'}), 409
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    if row:
        db.delete_design_by_filename(filename)
    db.register_design(filename, row.get('owner') if row else username, is_private)
    sess.filename, sess.is_private = filename, is_private
    designer_web.save_draft(sess)
    warnings = sess.validity_warnings()
    msg = f'Saved as {filename}.'
    if warnings:
        msg += ' Note, the designer reports: ' + '; '.join(warnings)
    return designer_reply(sess, saved=filename, notice=msg)


@app.route('/designer/api/pdf', methods=['GET'])
@login_required
def designer_pdf():
    sess, _ = designer_web.get_session(session['username'])
    try:
        pdf = sess.make_pdf()
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': f'The record sheet could not be made: {e}'}), 500
    if not pdf:
        return jsonify({'error': 'The record sheet could not be made.'}), 500
    name = (os.path.splitext(sess.filename)[0] or 'car_design') + '.pdf'
    return send_file(BytesIO(pdf), mimetype='application/pdf', as_attachment=False, download_name=name)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/get_session_user')
def get_session_user():
    username = session.get('username')
    if username:
        return jsonify({
            'username': username,
            'is_admin': username == 'admin'
        }), 200
    return jsonify({'error': 'Not logged in'}), 401

@app.route('/register', methods=['GET', 'POST'])
def register():
    error   = None
    success = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email    = request.form.get('email',    '').strip()
        password = request.form.get('password', '').strip()
        confirm  = request.form.get('confirm_password', '').strip()
        phone    = request.form.get('phone',    '').strip()

        if not username or not email or not password:
            error = 'Username, email and password are required.'
        elif '@' not in email or '.' not in email:
            error = 'Please enter a valid email address.'
        elif password != confirm:
            error = 'Passwords do not match.'
        elif len(password) < 8:
            error = 'Password must be at least 8 characters.'
        elif phone and not normalize_phone(phone):
            error = 'Invalid phone number. Use international format, e.g. +12155551234'
        else:
            credentials = load_credentials()
            if username in credentials:
                error = 'That username is already taken.'
            elif email_already_registered(email):
                error = 'That email address is already associated with an account.'
            elif phone and phone_already_registered(phone):
                error = 'That phone number is already associated with an account.'
            else:
                hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
                credentials[username] = {
                    'password': hashed.decode('utf-8'),
                    'email':    email,
                    'phone':    normalize_phone(phone)
                }
                save_credentials(credentials)
                success = 'Account created! You can now log in.'
                if normalize_phone(phone):
                    send_sms(normalize_phone(phone),
                             f'Welcome to Car Wars Online, {username}!')

    return render_template('register.html', error=error, success=success)

# ── Admin Route ───────────────────────────────────────────────────────────────

@app.route('/admin')
@admin_required
def admin():
    return render_template('admin.html')

# ── Admin API Routes ──────────────────────────────────────────────────────────

@app.route('/admin/games', methods=['GET'])
@admin_required
def admin_list_games():
    try:
        return jsonify(db.get_all_games()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/games/<game_id>', methods=['DELETE'])
@admin_required
def admin_delete_game(game_id):
    try:
        db.delete_game(game_id)
        return jsonify({'message': 'Game deleted'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/games/<game_id>/status', methods=['POST'])
@admin_required
def admin_update_game_status(game_id):
    data   = request.get_json()
    status = data.get('status', '').strip()
    if status not in ('waiting', 'active', 'done'):
        return jsonify({'error': 'Invalid status'}), 400
    try:
        db.update_game_status(game_id, status)
        return jsonify({'message': 'Status updated'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/players', methods=['GET'])
@admin_required
def admin_list_players():
    try:
        game_id = request.args.get('game_id')
        if game_id:
            return jsonify(db.get_game_players(game_id)), 200
        games  = db.get_all_games()
        result = []
        for game in games:
            players = db.get_game_players(game['id'])
            for p in players:
                p['game_name'] = game['name']
                result.append(p)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/players/<game_id>/<username>', methods=['DELETE'])
@admin_required
def admin_remove_player(game_id, username):
    try:
        db.leave_game(game_id, username)
        return jsonify({'message': 'Player removed'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/designs', methods=['GET'])
@admin_required
def admin_list_designs():
    try:
        conn = db.get_db()
        rows = conn.execute(
            'SELECT * FROM designs ORDER BY owner, name'
        ).fetchall()
        conn.close()
        return jsonify([dict(r) for r in rows]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/designs/<design_id>/privacy', methods=['POST'])
@admin_required
def admin_update_design_privacy(design_id):
    data       = request.get_json()
    is_private = 1 if data.get('is_private') else 0
    try:
        conn = db.get_db()
        conn.execute('UPDATE designs SET is_private = ? WHERE id = ?',
                     (is_private, design_id))
        conn.commit()
        conn.close()
        return jsonify({'message': 'Privacy updated'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/designs/<design_id>', methods=['DELETE'])
@admin_required
def admin_delete_design(design_id):
    try:
        conn = db.get_db()
        row  = conn.execute(
            'SELECT filename FROM designs WHERE id = ?', (design_id,)
        ).fetchone()
        if row:
            filepath = os.path.join(UPLOAD_FOLDER_DESIGN, row['filename'])
            if os.path.exists(filepath):
                os.remove(filepath)
            conn.execute('DELETE FROM designs WHERE id = ?', (design_id,))
            conn.commit()
        conn.close()
        return jsonify({'message': 'Design deleted'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/maps', methods=['GET'])
@admin_required
def admin_list_maps():
    try:
        conn = db.get_db()
        rows = conn.execute('SELECT * FROM maps ORDER BY name').fetchall()
        conn.close()
        return jsonify([dict(r) for r in rows]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/maps/<map_id>', methods=['DELETE'])
@admin_required
def admin_delete_map(map_id):
    try:
        conn = db.get_db()
        row  = conn.execute(
            'SELECT filename FROM maps WHERE id = ?', (map_id,)
        ).fetchone()
        if row:
            filepath = os.path.join(UPLOAD_FOLDER_MAP, row['filename'])
            if os.path.exists(filepath):
                os.remove(filepath)
            conn.execute('DELETE FROM maps WHERE id = ?', (map_id,))
            conn.commit()
        conn.close()
        return jsonify({'message': 'Map deleted'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/dropped-images', methods=['GET'])
@admin_required
def admin_list_dropped_images():
    try:
        conn = db.get_db()
        # Retrieves the image primary keys, payload data, and timestamps sorted cleanly
        rows = conn.execute('SELECT name, base64_data, uploaded_at FROM dropped_images ORDER BY name').fetchall()
        conn.close()
        return jsonify([dict(r) for r in rows]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/dropped-images/<path:name>', methods=['DELETE'])
@admin_required
def admin_delete_dropped_image(name):
    try:
        # Decodes names that have special characters or spaces passed from the frontend
        decoded_name = urllib.parse.unquote(name)

        conn = db.get_db()
        # Executes row deletion directly on your primary key
        conn.execute('DELETE FROM dropped_images WHERE name = ?', (decoded_name,))
        conn.commit()
        conn.close()

        return jsonify({'status': 'success', 'message': f'Dropped image {decoded_name} deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ── SMS Routes ────────────────────────────────────────────────────────────────

@app.route('/send_sms_notification', methods=['POST'])
@login_required
def send_sms_notification():
    data    = request.get_json()
    message = data.get('message', '').strip()
    if not message:
        return jsonify({'error': 'Message is required'}), 400
    phone = get_user_phone(session['username'])
    if not phone:
        return jsonify({'error': 'No phone number on file'}), 400
    success = send_sms(phone, message)
    if success:
        return jsonify({'message': 'SMS sent'}), 200
    return jsonify({'error': 'Failed to send SMS'}), 500

@app.route('/send_game_invite', methods=['POST'])
@login_required
def send_game_invite():
    data      = request.get_json()
    recipient = data.get('username',  '').strip()
    game_name = data.get('game_name', '').strip()
    if not recipient or not game_name:
        return jsonify({'error': 'username and game_name are required'}), 400
    credentials = load_credentials()
    if recipient not in credentials:
        return jsonify({'error': 'Player not found'}), 404
    phone = get_user_phone(recipient)
    if not phone:
        return jsonify({'error': f'{recipient} has no phone number on file'}), 400
    sender  = session['username']
    message = (f'Car Wars Online: {sender} has invited you to join '
               f'"{game_name}". Log in to accept!')
    success = send_sms(phone, message)
    if success:
        return jsonify({'message': f'Invite sent to {recipient}'}), 200
    return jsonify({'error': 'Failed to send invite'}), 500

@app.route('/request_password_reset', methods=['POST'])
def request_password_reset():
    data     = request.get_json()
    username = data.get('username', '').strip()
    if not username:
        return jsonify({'error': 'Username is required'}), 400
    credentials = load_credentials()
    if username not in credentials:
        return jsonify({'message': 'If that account exists and has a phone number, a code has been sent.'}), 200
    phone = get_user_phone(username)
    if not phone:
        return jsonify({'message': 'If that account exists and has a phone number, a code has been sent.'}), 200
    code = str(random.randint(100000, 999999))
    session[f'reset_code_{username}'] = code
    send_sms(phone, f'Car Wars Online: Your password reset code is {code}.')
    return jsonify({'message': 'If that account exists and has a phone number, a code has been sent.'}), 200

@app.route('/verify_reset_code', methods=['POST'])
def verify_reset_code():
    data         = request.get_json()
    username     = data.get('username',     '').strip()
    code         = data.get('code',         '').strip()
    new_password = data.get('new_password', '').strip()
    if not username or not code or not new_password:
        return jsonify({'error': 'username, code and new_password are required'}), 400
    if len(new_password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters'}), 400
    stored_code = session.get(f'reset_code_{username}')
    if not stored_code or stored_code != code:
        return jsonify({'error': 'Invalid or expired reset code'}), 400
    credentials = load_credentials()
    if username not in credentials:
        return jsonify({'error': 'User not found'}), 404
    hashed = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
    credentials[username]['password'] = hashed.decode('utf-8')
    save_credentials(credentials)
    session.pop(f'reset_code_{username}', None)
    return jsonify({'message': 'Password reset successfully'}), 200

# ── Game Routes ───────────────────────────────────────────────────────────────

# The Action Time Limit a game's author may choose (Create Game dialog), in seconds; None is "No limit (wait forever)". The
# shortest, 30 seconds, allows for internet latency, processing delays and a cup of coffee.
ACTION_TIME_LIMITS = (30, 60, 5 * 60, 15 * 60, 30 * 60, 3600, 2 * 3600, 4 * 3600, 8 * 3600, 86400, 7 * 86400)


@app.route('/create_game', methods=['POST'])
@login_required
def create_game():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data received'}), 400

    name        = data.get('name',        '').strip()
    map_file    = os.path.basename(data.get('map', '').strip())
    max_players = data.get('max_players', 2)
    division    = data.get('division',    5000)
    min_initial_speed = data.get('min_initial_speed', 0)
    max_initial_speed = data.get('initial_speed', 0)
    auto_start  = bool(data.get('auto_start', False))
    alt_burn_mods = bool(data.get('alt_burn_mods', False))     # the Optional Fire Rules (burn mods, rulebook p.43)
    action_limit = data.get('action_time_limit_seconds')        # seconds before an idle player is skipped; None/absent: no limit
    if action_limit in (None, '', 'forever'):
        action_limit = None
    else:
        try:
            action_limit = int(action_limit)
        except (TypeError, ValueError):
            action_limit = -1
        if action_limit not in ACTION_TIME_LIMITS:
            return jsonify({'error': 'Choose an Action Time Limit from the list (30 seconds to 1 week), or No limit.'}), 400

    if not name:
        return jsonify({'error': 'Game name is required'}), 400
    if not map_file:
        return jsonify({'error': 'Map selection is required'}), 400
    if max_players < 2:
        return jsonify({'error': 'At least 2 players are required'}), 400

    try:
        min_initial_speed, max_initial_speed = int(min_initial_speed), int(max_initial_speed)
    except (TypeError, ValueError):
        return jsonify({'error': 'Starting speed limits must be numbers'}), 400
    if (not 0 <= min_initial_speed <= max_initial_speed <= 300
            or min_initial_speed % 5 or max_initial_speed % 5):
        return jsonify({'error': 'Starting speed limits must be multiples of 5 between 0 and 300, '
                                 'with the minimum no higher than the maximum.'}), 400

    try:
        game_id = db.create_game(
            name          = name,
            map_file      = map_file,
            max_players   = max_players,
            division      = division,
            created_by    = session['username'],
            min_initial_speed = min_initial_speed,
            initial_speed = max_initial_speed,
            auto_start    = auto_start,
            alt_burn_mods = alt_burn_mods,
            action_time_limit_seconds = action_limit
        )

        # Create T1P0 immediately so the map renders as soon as the
        # game exists, even before any players have joined.
        t1p0_filename = create_t1p0_file(game_id, name, map_file)
        if not t1p0_filename:
            print(f'Warning: T1P0 file could not be created for game {game_id}')

        return jsonify({
            'message':   'Game created successfully',
            'id':        game_id,
            'game_file': t1p0_filename
        }), 201

    except Exception as e:
        print(f'Error creating game: {e}')
        return jsonify({'error': 'Failed to create game'}), 500

@app.route('/list_games', methods=['GET'])
@login_required
def list_games():
    try:
        games = db.get_all_games()
        for g in games:
            g['min_initial_speed'], g['max_initial_speed'] = game_speed_limits(g)
        return jsonify(games), 200
    except Exception as e:
        print(f'Error listing games: {e}')
        return jsonify({'error': 'Failed to retrieve games'}), 500

@app.route('/list_startable_games', methods=['GET'])
def list_startable_games():
    # Retrieve the username from the active session cookie
    username = session.get('username')
    if not username:
        return jsonify({"error": "Unauthorized"}), 401

    try:
        # Pull the newly expanded list from database.py
        games = db.get_startable_games_for_user(username)
        return jsonify(games), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get_game/<game_id>', methods=['GET'])
@login_required
def get_game(game_id):
    try:
        game = db.get_game(game_id)
        if not game:
            return jsonify({'error': 'Game not found'}), 404
        return jsonify(game), 200
    except Exception as e:
        print(f'Error getting game: {e}')
        return jsonify({'error': 'Failed to retrieve game'}), 500

@app.route('/start_game', methods=['POST'])
@login_required
def start_game():
    data    = request.get_json()
    game_id = data.get('game_id', '').strip()

    if not game_id:
        return jsonify({'error': 'game_id is required'}), 400

    try:
        game = db.get_game(game_id)
        if not game:
            return jsonify({'error': 'Game not found'}), 404
        if game['created_by'] != session['username']:
            return jsonify({'error': 'Only the game creator can start this game'}), 403
        if game['status'] != 'waiting':
            return jsonify({'error': 'Game is not in waiting status'}), 400

        # Find existing T1P0
        t1p0_path = find_t1p0_path(game_id, game['name'])
        if not t1p0_path:
            t1p0_filename = create_t1p0_file(game_id, game['name'], game['map'])
            if not t1p0_filename:
                return jsonify({'error': 'Failed to locate game file'}), 500
        else:
            t1p0_filename = os.path.basename(t1p0_path)

        # Create T1P1M
        t1p1m_filename = create_phase_file(
            game_id          = game_id,
            game_name        = game['name'],
            source_filename  = t1p0_filename,
            new_phase_suffix = 'T1P1M'
        )
        if not t1p1m_filename:
            return jsonify({'error': 'Failed to create T1P1M phase file'}), 500

        # Build and write movement queue into T1P1M
        build_and_write_movement_queue(game_id, game['name'], phase=1)

        # Every driver rolls reflexes now (the pages animate the rolls)
        try:
            ensure_reflex_rolls(game_id)
        except Exception:
            traceback.print_exc()

        db.update_game_status(game_id, 'active')

        return jsonify({
            'message':       f'Game "{game["name"]}" has started!',
            'game_file':     t1p0_filename,
            'movement_file': t1p1m_filename
        }), 200

    except Exception as e:
        traceback.print_exc()
        print(f'Error starting game: {e}')
        return jsonify({'error': 'Failed to start game'}), 500

@app.route('/update_game_status', methods=['POST'])
@login_required
def update_game_status():
    data    = request.get_json()
    game_id = data.get('game_id', '').strip()
    status  = data.get('status',  '').strip()
    if not game_id or not status:
        return jsonify({'error': 'game_id and status are required'}), 400
    if status not in ('waiting', 'active', 'done'):
        return jsonify({'error': 'status must be waiting, active, or done'}), 400
    try:
        db.update_game_status(game_id, status)
        return jsonify({'message': 'Status updated'}), 200
    except Exception as e:
        print(f'Error updating game status: {e}')
        return jsonify({'error': 'Failed to update status'}), 500

@app.route('/delete_game', methods=['POST'])
@login_required
def delete_game():
    data    = request.get_json()
    game_id = data.get('game_id', '').strip()
    if not game_id:
        return jsonify({'error': 'game_id is required'}), 400
    try:
        db.delete_game(game_id)
        return jsonify({'message': 'Game deleted'}), 200
    except Exception as e:
        print(f'Error deleting game: {e}')
        return jsonify({'error': 'Failed to delete game'}), 500

# ── Player Routes ─────────────────────────────────────────────────────────────

@app.route('/join_game', methods=['POST'])
@login_required
def join_game():
    data = request.get_json()
    game_id = data.get('game_id', '').strip()
    if not game_id:
        return jsonify({'error': 'game_id is required'}), 400
    design_choice = os.path.basename(data.get('design', '').strip())
    #driver_selected_speed = int(data.get('starting_speed', 0)) # Default fallback safety

    try:
        game = db.get_game(game_id)
        if not game:
            return jsonify({'error': 'Game not found'}), 404
        if game['status'] != 'waiting':
            return jsonify({'error': 'Game is no longer open to join'}), 400

        players = db.get_game_players(game_id)
        if len(players) >= game['max_players']:
            return jsonify({'error': 'Game is full'}), 400
        if db.is_player_in_game(game_id, session['username']):
            return jsonify({'error': 'You are already in this game'}), 400

        lo, hi, top = starting_speed_limits(game, design_choice)      # the game's range, capped at the design's top speed
        if hi < lo:
            return jsonify({'error': f'"{design_choice}" has a top speed of {top:g} mph, below this game\'s '
                                     f'minimum starting speed of {lo} mph.'}), 400
        raw_speed = data.get('starting_speed')
        try:
            driver_selected_speed = lo if raw_speed is None else int(raw_speed)
        except (TypeError, ValueError):
            return jsonify({'error': 'starting_speed must be a number'}), 400
        if not lo <= driver_selected_speed <= hi or driver_selected_speed % 5:
            return jsonify({'error': f'Starting speed must be between {lo} and {hi} mph, in steps of 5, '
                                     f'for this game' + (f' and a design with a top speed of {top:g} mph.' if top is not None else '.')}), 400

        game_division = int(game.get('division') or 0)
        if game_division and design_division(design_choice) != game_division:
            return jsonify({'error': f'This game is for {game_division // 1000}K designs, '
                                     f'and "{design_choice}" is not one.'}), 400
        if design_choice not in visible_design_names(session['username']):
            return jsonify({'error': f'"{design_choice}" is not available to you.'}), 400

        car_image_name = data.get('car_image_name', '').strip()
        t1p0_path = find_t1p0_path(game_id, game['name'])

        # ── NEW: SERVER-SIDE DUPLICATE CHECK ──
        if t1p0_path and car_image_name:
            existing_records = read_game_file(t1p0_path)
            for record in existing_records:
                # Enforce space-stripping normalization on keys to ensure reliable evaluation
                normalized_record = {str(k).replace(' ', ''): v for k, v in record.items()}
                if normalized_record.get('CarPosition') == 'CarPosition':
                    if normalized_record.get('car_image_name') == car_image_name:
                        return jsonify({
                            'error': f'The car image "{car_image_name}" has already been claimed by another player.'
                        }), 400

        # Unique index assignment (1-based index)
        position_number = len(players) + 1
        db.join_game(game_id, session['username'], design_choice, position_number)

        source_design_path = os.path.join(UPLOAD_FOLDER_DESIGN, design_choice)

        if position_number and os.path.exists(source_design_path):
            game_dir = game_dir_path(game_id)
            os.makedirs(game_dir, exist_ok=True)

            snapshot_filename = f"player_{position_number}_{design_choice}"
            destination_path = os.path.join(game_dir, snapshot_filename)

            try:
                shutil.copy2(source_design_path, destination_path)
                print(f"[DESIGN SNAPSHOT] Copied {design_choice} -> {snapshot_filename}")
            except Exception as copy_err:
                print(f"[DESIGN SNAPSHOT ERROR] Failed to copy design file: {copy_err}")

        if t1p0_path and car_image_name:
            # Inject player name along with position number for strict map tracking updates
            success = add_car_position_to_file(
                filepath=t1p0_path,
                position_number=position_number,
                car_image_name=car_image_name,
                owner_username=session['username'],
                initial_velocity=driver_selected_speed, # <-- Pass the driver variable forward
                design=design_choice # Pass parameters forward to trace file layers nativel
            )
            if not success:
                print(f'Warning: could not serialize CarPosition for {session["username"]}')

        # Evaluates game countdown auto-start rule conditions
        updated_players = db.get_game_players(game_id)
        game_now_full = len(updated_players) >= game['max_players']
        if game_now_full and game['auto_start']:
            db.update_game_status(game_id, 'active')

        return jsonify({
            'message': f'{session["username"]} joined — game is full and auto-started!' if (game_now_full and game['auto_start']) else f'{session["username"]} joined the game',
            'auto_started': game_now_full and game['auto_start'],
            'game_file': os.path.basename(t1p0_path) if t1p0_path else ''
        }), 200
    except Exception as e:
        print(f'Error joining game structural routine: {e}')
        return jsonify({'error': 'Failed to join game'}), 500

@app.route('/design_walkaround', methods=['GET'])
@login_required
def design_walkaround():
    """The Walkaround lines (as on the Designer's PDF record sheet) for ?design=<file name>, so a player joining a game can
    see what a design is. Only designs this player may use are described."""
    name = os.path.basename(request.args.get('design', '').strip())
    if not name or name not in visible_design_names(session['username']):
        return jsonify({'error': 'Design not available'}), 404
    record, _ = read_snapshot(os.path.join(UPLOAD_FOLDER_DESIGN, name))
    if record is None:
        return jsonify({'error': 'Design could not be read'}), 500
    top = design_top_speed(name)
    return jsonify({'design': name, 'lines': walkaround_lines(record), 'top_speed': top}), 200

@app.route('/starting_speed_limits/<game_id>', methods=['GET'])
@login_required
def get_starting_speed_limits(game_id):
    """The starting speeds the join dialog may offer for ?design=<file name> in this game (see starting_speed_limits)."""
    game = db.get_game(str(game_id).strip())
    if not game:
        return jsonify({'error': 'Game not found'}), 404
    lo, hi, top = starting_speed_limits(game, request.args.get('design', '').strip() or None)
    game_lo, game_hi = game_speed_limits(game)
    return jsonify({'min': lo, 'max': hi, 'top_speed': top, 'game_min': game_lo, 'game_max': game_hi}), 200

@app.route('/get_game_players/<game_id>', methods=['GET'])
@login_required
def get_game_players(game_id):
    try:
        return jsonify(db.get_game_players(game_id)), 200
    except Exception as e:
        print(f'Error getting players: {e}')
        return jsonify({'error': 'Failed to retrieve players'}), 500

@app.route('/set_player_design', methods=['POST'])
@login_required
def set_player_design():
    data    = request.get_json()
    game_id = data.get('game_id', '').strip()
    design  = os.path.basename(data.get('design', '').strip())
    if not game_id or not design:
        return jsonify({'error': 'game_id and design are required'}), 400
    try:
        db.set_player_design(game_id, session['username'], design)

        # ── Snapshot the selected design into the game's directory ──
        # Copies ./uploads/designs/<design> to ./games/<game_id>/player_<N>_<design>
        # so combat can track per-player damage/ammo without touching the shared library copy.
        players = db.get_game_players(game_id)
        player_entry = next((p for p in players if p['username'] == session['username']), None)

        if player_entry:
            position_number = player_entry.get('position_number')
            source_design_path = os.path.join(UPLOAD_FOLDER_DESIGN, design)

            if position_number and os.path.exists(source_design_path):
                game_dir = game_dir_path(game_id)
                os.makedirs(game_dir, exist_ok=True)

                snapshot_filename = f"player_{position_number}_{design}"
                destination_path = os.path.join(game_dir, snapshot_filename)

                try:
                    shutil.copy2(source_design_path, destination_path)
                    print(f"[DESIGN SNAPSHOT] Copied {design} -> {snapshot_filename}")
                except Exception as copy_err:
                    print(f"[DESIGN SNAPSHOT ERROR] Failed to copy design file: {copy_err}")
            else:
                if not position_number:
                    print(f"[DESIGN SNAPSHOT WARNING] No position_number found for {session['username']} in game {game_id}")
                if not os.path.exists(source_design_path):
                    print(f"[DESIGN SNAPSHOT WARNING] Source design not found: {source_design_path}")
        else:
            print(f"[DESIGN SNAPSHOT WARNING] Could not find player entry for {session['username']} in game {game_id}")

        return jsonify({'message': 'Design assigned'}), 200
    except Exception as e:
        print(f'Error setting design: {e}')
        return jsonify({'error': 'Failed to assign design'}), 500

@app.route('/set_player_car_image', methods=['POST'])
@login_required
def set_player_car_image():
    data           = request.get_json()
    game_id        = data.get('game_id',        '').strip()
    car_image_name = data.get('car_image_name', '').strip()
    if not game_id or not car_image_name:
        return jsonify({'error': 'game_id and car_image_name are required'}), 400
    try:
        db.set_player_car_image(game_id, session['username'], car_image_name)
        return jsonify({'message': 'Car image assigned'}), 200
    except Exception as e:
        print(f'Error setting car image: {e}')
        return jsonify({'error': 'Failed to assign car image'}), 500

@app.route('/set_player_ready', methods=['POST'])
@login_required
def set_player_ready():
    data     = request.get_json()
    game_id  = data.get('game_id', '').strip()
    is_ready = bool(data.get('is_ready', False))
    if not game_id:
        return jsonify({'error': 'game_id is required'}), 400
    try:
        db.set_player_ready(game_id, session['username'], is_ready)
        status = db.get_player_ready_status(game_id)
        if status['all_ready'] and status['count'] >= 2:
            db.update_game_status(game_id, 'active')
            return jsonify({
                'message':     'All players ready — game started!',
                'game_active': True
            }), 200
        return jsonify({
            'message':     'Ready status updated',
            'game_active': False,
            'ready_count': sum(1 for p in status['players'] if p['is_ready']),
            'total_count': status['count']
        }), 200
    except Exception as e:
        print(f'Error setting ready status: {e}')
        return jsonify({'error': 'Failed to set ready status'}), 500

@app.route('/leave_game', methods=['POST'])
@login_required
def leave_game():
    data    = request.get_json()
    game_id = data.get('game_id', '').strip()
    if not game_id:
        return jsonify({'error': 'game_id is required'}), 400
    try:
        db.leave_game(game_id, session['username'])
        return jsonify({'message': f'{session["username"]} left the game'}), 200
    except Exception as e:
        print(f'Error leaving game: {e}')
        return jsonify({'error': 'Failed to leave game'}), 500

# ── Spectator Routes ──────────────────────────────────────────────────────────

@app.route('/spectate_game', methods=['POST'])
@login_required
def spectate_game():
    data    = request.get_json()
    game_id = data.get('game_id', '').strip()
    if not game_id:
        return jsonify({'error': 'game_id is required'}), 400
    try:
        game = db.get_game(game_id)
        if not game:
            return jsonify({'error': 'Game not found'}), 404
        if db.is_player_in_game(game_id, session['username']):
            return jsonify({'error': 'You are already a player in this game'}), 400
        db.add_spectator(game_id, session['username'])
        return jsonify({'message': f'Now spectating "{game["name"]}"'}), 200
    except Exception as e:
        print(f'Error spectating game: {e}')
        return jsonify({'error': 'Failed to spectate game'}), 500

@app.route('/get_spectators/<game_id>', methods=['GET'])
@login_required
def get_spectators(game_id):
    try:
        return jsonify(db.get_spectators(game_id)), 200
    except Exception as e:
        print(f'Error getting spectators: {e}')
        return jsonify({'error': 'Failed to retrieve spectators'}), 500

# ── Map Routes ────────────────────────────────────────────────────────────────

@app.route('/list_maps', methods=['GET'])
@login_required
def list_maps():
    try:
        maps = db.get_all_maps()
        return jsonify([m['filename'] for m in maps]), 200
    except Exception as e:
        print(f'Error listing maps: {e}')
        return jsonify({'error': 'Failed to retrieve maps'}), 500

def list_game_files2(game_id):
    try:
        all_files  = os.listdir(GAME_FOLDER)
        game_files = [f for f in all_files if f.startswith(game_id)]
        return jsonify({'files': game_files}), 200
    except Exception as e:
        print(f'Error listing game files: {e}')
        return jsonify({'error': 'Failed to list game files'}), 500

@app.route('/list_game_files/<game_id>', methods=['GET'])
@login_required
def list_game_files(game_id):
    """
    Lists only turn/phase files (T#P#[M|C] or T#P0/EOT) inside a game's
    dedicated directory. Player design snapshots (Player_N_car.txt) are
    intentionally excluded, since the client's phase navigator only
    understands the T#P# naming pattern.
    """
    try:
        game_dir = game_dir_path(game_id)
        if not os.path.isdir(game_dir):
            return jsonify({'files': []}), 200

        all_files = os.listdir(game_dir)
        game_files = [f for f in all_files if re.match(r'^T\d+P', f) and f.endswith('.txt')]
        return jsonify({'files': game_files}), 200
    except Exception as e:
        print(f'Error listing game files: {e}')
        return jsonify({'error': 'Failed to list game files'}), 500

@app.route('/list_my_games', methods=['GET'])
@login_required
def list_my_games():
    try:
        conn = db.get_db()
        rows = conn.execute('''
            SELECT g.*, gp.design, gp.position_number, gp.car_image
            FROM games g
            JOIN game_players gp ON gp.game_id = g.id
            WHERE gp.username = ?
            ORDER BY g.created_at DESC
        ''', (session['username'],)).fetchall()
        conn.close()
        return jsonify([dict(r) for r in rows]), 200
    except Exception as e:
        print(f'Error listing games for {session["username"]}: {e}')
        return jsonify({'error': 'Failed to retrieve your games'}), 500

# ── Design Routes ─────────────────────────────────────────────────────────────

@app.route('/list_designs', methods=['GET'])
@login_required
def list_designs():
    try:
        names = visible_design_names(session['username'])
        division = request.args.get('division', type=int)
        if division is not None:
            names = [n for n in names if design_division(n) == division]
        return jsonify(names), 200
    except Exception as e:
        print(f'Error listing designs: {e}')
        return jsonify({'error': 'Failed to retrieve designs'}), 500

@app.route('/list_my_designs/<username>', methods=['GET'])
@login_required
def list_my_designs(username):
    try:
        designs = db.get_designs_by_owner(username)
        return jsonify([d['filename'] for d in designs]), 200
    except Exception as e:
        print(f'Error listing designs for {username}: {e}')
        return jsonify({'error': 'Failed to retrieve designs'}), 500

# ── Upload Helpers ────────────────────────────────────────────────────────────

def safe_upload_name(raw):
    """Reduce an uploaded file's name to a plain name with no folders
    (werkzeug's secure_filename), and accept only .txt files.  Returns
    (name, None) or (None, error message)."""
    name = secure_filename(raw or '')
    if not name:
        return None, 'That file name cannot be used. Use letters, numbers, dashes and underscores.'
    if not name.lower().endswith('.txt'):
        return None, 'Only .txt files can be uploaded.'
    return name, None

def save_uploaded_file(folder, filename=None):
    if 'file' not in request.files:
        return None, None, (jsonify({'error': 'No file in request'}), 400)
    file = request.files['file']
    if file.filename == '':
        return None, None, (jsonify({'error': 'No file selected'}), 400)
    if filename is None:
        filename, problem = safe_upload_name(file.filename)
        if problem:
            return None, None, (jsonify({'error': problem}), 400)
    save_path = os.path.join(folder, filename)
    file.save(save_path)
    print(f'File saved to: {save_path}')
    return save_path, filename, None

# ── Upload Routes ─────────────────────────────────────────────────────────────

@app.route('/upload_designs', methods=['POST'])
@login_required
def upload_designs():
    is_private = request.form.get('is_private', 'false').lower() == 'true'
    overwrite  = request.form.get('overwrite',  'false').lower() == 'true'

    if 'file' not in request.files or request.files['file'].filename == '':
        return jsonify({'error': 'No file selected'}), 400

    incoming_filename, problem = safe_upload_name(request.files['file'].filename)
    if problem:
        return jsonify({'error': problem}), 400
    file_content      = request.files['file'].read()
    request.files['file'].seek(0)

    try:
        data       = ast.literal_eval(file_content.decode('utf-8'))
        total_cost = data[0].get('total_cost', None) if isinstance(data, list) else None
    except Exception:
        total_cost = None

    if total_cost is not None:
        prefix         = get_division_prefix(total_cost)
        final_filename = prefix + incoming_filename
    else:
        final_filename = incoming_filename

    final_path = os.path.join(UPLOAD_FOLDER_DESIGN, final_filename)

    if os.path.exists(final_path) and not overwrite:
        return jsonify({
            'error':    'file_exists',
            'filename': final_filename,
            'message':  f'A file named "{final_filename}" already exists.'
        }), 409

    save_path, filename, err = save_uploaded_file(UPLOAD_FOLDER_DESIGN, incoming_filename)
    if err:
        return err

    if total_cost is not None:
        new_path = os.path.join(UPLOAD_FOLDER_DESIGN, final_filename)
        if save_path != new_path:
            if os.path.exists(new_path):
                os.remove(new_path)
            os.rename(save_path, new_path)
        filename = final_filename

    if overwrite:
        db.delete_design_by_filename(final_filename)

    db.register_design(filename, session['username'], is_private)
    return jsonify({'message': 'Upload successful', 'filename': filename}), 200

@app.route('/upload_maps', methods=['POST'])
@login_required
def upload_maps():
    overwrite = request.form.get('overwrite', 'false').lower() == 'true'

    if 'file' not in request.files or request.files['file'].filename == '':
        return jsonify({'error': 'No file selected'}), 400

    incoming_filename, problem = safe_upload_name(request.files['file'].filename)
    if problem:
        return jsonify({'error': problem}), 400
    final_path        = os.path.join(UPLOAD_FOLDER_MAP, incoming_filename)

    if os.path.exists(final_path) and not overwrite:
        return jsonify({
            'error':    'file_exists',
            'filename': incoming_filename,
            'message':  f'A file named "{incoming_filename}" already exists.'
        }), 409

    _, filename, err = save_uploaded_file(UPLOAD_FOLDER_MAP, incoming_filename)
    if err:
        return err

    if overwrite:
        db.delete_map_by_filename(filename)

    db.register_map(filename, session['username'])
    return jsonify({'message': 'Upload successful', 'filename': filename}), 200

# ── Car Image Routes ──────────────────────────────────────────────────────────

@app.route('/upload_car_image', methods=['POST'])
@login_required
def upload_car_image():
    if 'file' not in request.files or request.files['file'].filename == '':
        return jsonify({'error': 'No file selected'}), 400

    image_name = request.form.get('image_name', '').strip()
    is_private = request.form.get('is_private', 'false').lower() == 'true'

    if not image_name:
        return jsonify({'error': 'Image name is required'}), 400

    file = request.files['file']

    try:
        file_bytes  = file.read()
        base64_data = base64.b64encode(file_bytes).decode('utf-8')
        test_image  = Image.open(BytesIO(file_bytes))
        w, h = test_image.size
        if w != 21 or h != 41:
            return jsonify({
                'error': f'Car image must be 21x41 pixels. This image is {w}x{h}.'
            }), 400
    except Exception as e:
        return jsonify({'error': f'Invalid image file: {str(e)}'}), 400

    success = db.register_car_image(
        name        = image_name,
        owner       = session['username'],
        base64_data = base64_data,
        is_private  = is_private
    )

    if not success:
        return jsonify({
            'error': f'A car image named "{image_name}" already exists. '
                     f'Please choose a different name.'
        }), 409

    return jsonify({'message': f'Car image "{image_name}" uploaded successfully.'}), 200

@app.route('/list_car_images', methods=['GET'])
@login_required
def list_car_images():
    try:
        images = db.get_car_images_for_user(session['username'])
        return jsonify([{'name': i['name'], 'owner': i['owner']}
                        for i in images]), 200
    except Exception as e:
        print(f'Error listing car images: {e}')
        return jsonify({'error': 'Failed to retrieve car images'}), 500

@app.route('/get_car_image/<name>', methods=['GET'])
@login_required
def get_car_image(name):
    try:
        image = db.get_car_image_by_name(name)
        if not image:
            return jsonify({'error': 'Car image not found'}), 404
        if image['is_private'] and image['owner'] != session['username']:
            return jsonify({'error': 'Access denied'}), 403
        return jsonify({
            'name':        image['name'],
            'owner':       image['owner'],
            'base64_data': image['base64_data'],
            'is_private':  image['is_private']
        }), 200
    except Exception as e:
        print(f'Error getting car image: {e}')
        return jsonify({'error': 'Failed to retrieve car image'}), 500

# ── Map Rendering ─────────────────────────────────────────────────────────────

@app.route('/render_map/<filename>', methods=['GET'])
@login_required
def render_map(filename):
    filename = os.path.basename(filename)

    # BUG FIX: Check if it's an active game file (contains Turn/Phase signifiers)
    if "T" in filename and "P" in filename and filename.endswith('.txt'):
        map_path = os.path.join(GAME_FOLDER, filename)
    else:
        map_path = os.path.join(UPLOAD_FOLDER_MAP, filename)

    if not os.path.exists(map_path):
        print(f"[RENDER ERROR] File not found at path: {map_path}")
        return jsonify({'error': 'Map file target not found'}), 404

    try:
        renderer = MapRenderer()
        image = renderer.render_from_file(map_path)

        buffer = BytesIO()
        image.save(buffer, format='PNG')
        buffer.seek(0)

        response = send_file(buffer, mimetype='image/png')
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    except Exception as e:
        print(f'Error rendering map asset: {e}')
        return jsonify({'error': 'Failed to render map'}), 500

@app.route('/map_file_timestamp/<filename>', methods=['GET'])
@login_required
def map_file_timestamp(filename):
    filename = os.path.basename(filename)

    # BUG FIX: Direct the time validation check to the correct folder
    if "T" in filename and "P" in filename and filename.endswith('.txt'):
        map_path = os.path.join(GAME_FOLDER, filename)
    else:
        map_path = os.path.join(UPLOAD_FOLDER_MAP, filename)

    if not os.path.exists(map_path):
        return jsonify({'error': 'Target file not found for timestamp checking'}), 404
    try:
        mtime = os.path.getmtime(map_path)
        return jsonify({'filename': filename, 'mtime': mtime}), 200
    except Exception as e:
        print(f'Error getting file timestamp structure: {e}')
        return jsonify({'error': 'Failed to get timestamp'}), 500

@app.route('/get_map_max_players/<path:filename>', methods=['GET'])
def get_map_max_players(filename):
    file_path = os.path.join(UPLOAD_FOLDER_MAP, os.path.basename(filename))      # only a file in the maps folder

    if not os.path.exists(file_path):
        return jsonify({"max_players": 8, "default_players": 2}), 404

    max_position = 2 # Set absolute floor to at least 2 players

    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            for line in file:
                # Match lines containing 'position_number': 8.0 or variations
                # Handles floats, integers, and spaces flexibly
                match = re.search(r"'position_number'\s*:\s*([0-9.]+)", line)
                if match:
                    pos_val = float(match.group(1))
                    # Track the largest value found, cast to an integer
                    max_position = max(max_position, int(pos_val))

        return jsonify({
            "max_players": max_position,
            "default_players": max_position # Set default to the highest value found
        }), 200
    except Exception as e:
        return jsonify({"max_players": 8, "default_players": 2, "error": str(e)}), 500

@app.route('/api/game/maneuver', methods=['POST'])
def handle_game_maneuver():
    """
    Endpoint executed immediately when a player selects a driving vector button.
    Populates the in-memory RAM cache AND triggers the rules engine seamlessly.
    Defensively guarded against data-type mismatches and null payloads.
    """
    try:
        data = request.get_json() or {}

        # ── FIXED: Safe typecasting prevents AttributeError crashes on non-string inputs ──
        game_id = str(data.get('game_id', data.get('gameId', ''))).strip()
        maneuver = str(data.get('maneuver', data.get('maneuverCode', ''))).strip()

        username = session.get('username')
        if not username:
            return jsonify({"error": "Session profile expired. Please log back in."}), 401

        if not game_id or game_id == 'None' or not maneuver or maneuver == 'None':
            return jsonify({"error": "Missing valid game_id or maneuver code parameters in payload"}), 400

        maneuver = maneuver.upper()
        if maneuvers.parse(maneuver) is None:
            return jsonify({"error": f"Unknown maneuver {maneuver!r}."}), 400
        snap_rec, car_now = my_snapshot_and_car(game_id, username)
        reverse = bool((snap_rec or {}).get('reverse'))
        why_not = maneuvers.legal(maneuver, snap_rec, int(float((car_now or {}).get('current_speed', 0) or 0)),
                                  vehicle.kind(snap_rec or {}) != 'cycle')
        if why_not:
            return jsonify({"error": why_not}), 400
        problem = movement_violation(my_movement_entry(game_id, username), maneuver)
        if problem:
            return jsonify({"error": problem}), 400
        only_straight, crash_end = crash_preview(game_id, username, maneuver)
        if only_straight and maneuver not in ('STR', 'HALF'):
            return jsonify({"error": f"Your car can only go straight ahead this move: {only_straight}."}), 400

        draw_as = maneuver
        if maneuvers.is_plain(maneuver) and not reverse:
            success, result_data = GameEngine.process_player_movement(game_id, username, maneuver)
        else:                                     # drifts, swerves, skids, bootleggers, T-stops, pivots, anything in reverse
            success, result_data = ghost_for_spec(car_now, username, maneuvers.spec(maneuver, reverse), maneuver)
            draw_as = 'STR'                        # the ghost is placed at the true end of the path: drawn without a pivot

        if not success:
            print(f"[MANEUVER 400] game={game_id} user={username} maneuver={maneuver} -> {result_data}")
            return jsonify({"error": result_data}), 400

        ghost_node = result_data # Catch the dictionary object

        if ghost_node:
            # Space-agnostic key normalizer cleanup before memory caching
            clean_ghost = {str(k).replace(' ', ''): v for k, v in ghost_node.items()}

            # ── GHOST COORDINATE ALIGNMENT PATCH ──
            # Explicitly cross-map keys so the frontend canvas drawing template can find them safely
            if 'local_starting_x_qty' in clean_ghost and 'x' not in clean_ghost:
                clean_ghost['x'] = clean_ghost['local_starting_x_qty']
            elif 'x' in clean_ghost and 'local_starting_x_qty' not in clean_ghost:
                clean_ghost['local_starting_x_qty'] = clean_ghost['x']

            if 'local_starting_y_qty' in clean_ghost and 'y' not in clean_ghost:
                clean_ghost['y'] = clean_ghost['local_starting_y_qty']
            elif 'y' in clean_ghost and 'local_starting_y_qty' not in clean_ghost:
                clean_ghost['local_starting_y_qty'] = clean_ghost['y']

            cache_key = f"{game_id}-{username}"
            ACTIVE_PREVIEWS[cache_key] = clean_ghost # Update high-speed volatile cache

            if crash_end:                             # a crash result moves the car instead: show where it goes
                clean_ghost['local_starting_x_qty'], clean_ghost['local_starting_y_qty'] = crash_end['ax'], crash_end['ay']
                clean_ghost['orientation'] = crash_end['orientation']
                draw_as = 'STR'
            return jsonify({
                "status": "success",
                "crash_notes": crash_end['notes'] if crash_end else None,
                "ghost": {
                    "x": clean_ghost['local_starting_x_qty'],
                    "y": clean_ghost['local_starting_y_qty'],
                    "orientation": clean_ghost['orientation'],
                    # 🛠️ FIX: Ensure this exact property string is defined and sent down!
                    "maneuver_preview_type": draw_as,
                    "car_image_name": clean_ghost.get('car_image_name')
                }
            }), 200

    except Exception as e:
        print(f"[CRITICAL ROUTE CRASH] Exception inside handle_game_maneuver: {e}")
        return jsonify({"error": f"Maneuver preview pipeline tracking crash: {str(e)}"}), 500

@app.route('/api/game/fire', methods=['POST'])
def handle_game_fire():
    data = request.json
    game_id = data.get('game_id')
    username = data.get('username')

    if session.get('username') != username:
        return jsonify({"error": "Unauthorized action profile"}), 403

    try:
        success, message = GameEngine.process_player_combat(game_id, username)
        if success:
            return jsonify({"status": "success", "message": message}), 200
        return jsonify({"error": message}), 400
    except Exception as e:
        return jsonify({"error": f"Engine combat failure: {str(e)}"}), 500

@app.route('/api/game/confirm_move', methods=['POST'])
@login_required
def handle_game_confirm_move():
    """
    Commits a player's staged movement: spends their movement budget, resolves the move against
    walls and other cars (collision.resolve_move), advances the movement queue and, when everyone
    is finished, opens the combat file for this phase.

    Needs, defined elsewhere in this module:  movement_violation, car_dm_map, player_snapshot_paths, ACTIVE_PREVIEWS,
    read_game_file / write_game_file, game_dir_path.   Needs collision.py, damage.py and damage_io.py next to web_server.py.
    """

    data = request.get_json() or {}
    game_id = str(data.get('game_id', data.get('gameId', ''))).strip()
    maneuver = str(data.get('maneuver', data.get('maneuverCode', ''))).strip()
    username = session['username']

    if not game_id:
        return jsonify({'error': 'game_id is strictly required'}), 400

    game_dir = game_dir_path(game_id)
    if not os.path.isdir(game_dir):
        return jsonify({'error': f'No active game state directory found for ID: {game_id}'}), 404

    # The newest phase file by turn and phase number (not by name: 'T10P1M' sorts before 'T2P1M')
    latest = GameEngine.latest_phase_file(game_dir)
    if not latest:
        return jsonify({'error': f'No active game state tracking files found for ID: {game_id}'}), 404
    filepath = os.path.join(game_dir, latest)

    try:
        file_data = read_game_file(filepath)

        # ── 1. THE STAGED PREVIEW: what the player saw is what gets committed ──
        cache_key = f"{game_id}-{username}"
        ghost_node = ACTIVE_PREVIEWS.get(cache_key)
        if not ghost_node:
            # Nothing staged (already confirmed, or the server restarted). Refusing here also stops a
            # second click on Confirm from repeating the move.
            return jsonify({'error': 'Choose a maneuver first so a preview is staged, then confirm.'}), 400

        ghost_type = str(ghost_node.get('maneuver_preview_type', '')).strip()
        if not maneuver or maneuver == 'None':
            maneuver = ghost_type or 'STR'
        elif ghost_type and ghost_type != maneuver:
            print(f"[CONFIRM_MOVE] payload maneuver {maneuver!r} differs from the preview {ghost_type!r}; "
                  f"committing the preview")
            maneuver = ghost_type

        # ── 2. LOCATE THE MOVEMENT QUEUE ──
        queue_entry = None
        for i, entry in reversed(list(enumerate(file_data))):
            if entry.get('MovementQueue') == 'MovementQueue':
                queue_entry = entry
                break

        if queue_entry is None:
            return jsonify({'error': 'No movement queue tracking block found'}), 404

        if queue_entry.get('complete'):
            return jsonify({'error': 'Movement phase is already complete'}), 400

        players = queue_entry['players']
        for p in players:
            if 'moved_this_segment' not in p:
                p['moved_this_segment'] = False

        # This player's entry in the queue
        player = next((p for p in players if p['username'] == username
                       and not p['done'] and not p['moved_this_segment']), None)
        if player is None:
            return jsonify({'error': 'Not your turn, already moved this segment, or done with phase'}), 400

        first_active = next((p for p in players if not p['done'] and not p['moved_this_segment']), None)
        if first_active is None or first_active['username'] != username:
            return jsonify({'error': 'It is currently not your turn to execute a move based on speed initiative'}), 400

        # Is this maneuver legal for the movement left? (only a 1/2 left -> only the 1/2; no 1/2 left -> no 1/2)
        problem = movement_violation(player, maneuver)
        if problem:
            return jsonify({'error': problem}), 400

        # A car that cannot steer (tires lost on two corners) or is skidding, spinning or rolling only goes straight
        my_snap_path = player_snapshot_paths(game_id).get(username)
        my_snap = read_snapshot(my_snap_path)[0] if my_snap_path and os.path.exists(my_snap_path) else None
        only_straight = crash_motion.movement_restriction(my_snap, latest)
        if only_straight and maneuver not in ('STR', 'HALF'):
            return jsonify({'error': f'Your car can only go straight ahead this move: {only_straight}.'}), 400
        maneuver = maneuver.upper()
        reverse = bool((my_snap or {}).get('reverse'))
        car_speed_now = int(float(next((r for r in reversed(file_data) if r.get('CarPosition') == 'CarPosition'
                                        and r.get('owner') == username), {}).get('current_speed', 0) or 0))
        why_not = maneuvers.legal(maneuver, my_snap, car_speed_now, vehicle.kind(my_snap or {}) != 'cycle')
        if why_not:
            return jsonify({'error': why_not}), 400

        # ── 3. SPEND THE MOVEMENT ──
        if maneuvers.is_half(maneuver):
            player['remaining'] = player['remaining'] - 0.5
            player['half_remaining'] = player['half_remaining'] - 0.5
        else:
            player['remaining'] = player['remaining'] - 1.0
            player['full_remaining'] = player['full_remaining'] - 1

        # ── 3b. HANDLING: a bend costs the car its D-number in handling status, with a control roll -
        #        done after the move is resolved (see handling_event below), so its dice follow the move's ──

        # ── 4. MOVE THE CAR: resolve the maneuver against walls and other cars ──
        # (the old corner-swing block that used to live here is gone; resolve_move replaces it entirely)
        orig_idx, orig_car = None, None
        for idx, entry in reversed(list(enumerate(file_data))):
            if entry.get('CarPosition') == 'CarPosition' and entry.get('owner') == username:
                orig_idx, orig_car = idx, entry
                break

        collided = False
        speed_changes = []
        damage_reports = []
        dice_events = []
        if orig_car is not None:
            # plain numbers, read BEFORE anything is modified
            start_x = float(orig_car.get('local_starting_x_qty', 0))
            start_y = float(orig_car.get('local_starting_y_qty', 0))
            start_h = float(orig_car.get('orientation', 0))

            speed_before = int(float(orig_car.get('current_speed', 0)))          # the speed the collision happens at
            counters_before = counters_in(file_data)      # debris/obstacles on the map before this move (ones it produces never count)

            # Moving the car on a crash: Crash Table results rolled in an earlier phase move the car now (crash_motion.py).
            # The snapshot is settled (results used up, rolling damage) before the move, so later handling and damage read it fresh.
            driver_spec = maneuvers.spec(maneuver, reverse)          # the path the driver chose (forwards or in reverse)
            move_spec, crash_plan, crash_events, crash_reports = driver_spec, None, [], []
            if my_snap and (my_snap.get('pending_crash') or my_snap.get('crash_motion')):
                try:
                    crng = damage_module_rng()
                    rec_ev = crash_motion.try_spin_recovery(my_snap, speed_before, crng, username)
                    if rec_ev:
                        crash_events.append(rec_ev)
                    crash_plan = crash_motion.plan(my_snap, driver_spec, start_h, latest, half=maneuvers.is_half(maneuver))
                    if crash_plan['spec'] != driver_spec:
                        move_spec = crash_plan['spec']
                        ev, crash_reports, clog = crash_motion.commit(my_snap, crash_plan, username, latest, crng, speed_before)
                        crash_events += ev
                        print(f"[CRASH MOVE] {username}: {move_spec} - {'; '.join(clog)}")
                    write_snapshot(my_snap_path, my_snap, read_snapshot(my_snap_path)[1])
                except Exception as cm_err:
                    traceback.print_exc()
                    print(f"[CRASH MOVE ERROR] {cm_err}")
                    move_spec, crash_plan = driver_spec, None

            if crash_plan and (crash_events or move_spec != driver_spec):
                prefix = f"{os.path.splitext(latest)[0]}-"
                first_x = 1 + sum(len(r.get('dice') or []) for r in file_data if r.get('CrashMoveRecord'))
                shown = list(crash_events)
                if move_spec != driver_spec:                            # what the crash does to the move, before its dice
                    at = 1 if shown and shown[0].get('kind') == 'recovery' else 0
                    shown.insert(at, {'kind': 'crash-move', 'rolls': [], 'caption': f"{username} " + '; '.join(crash_plan['notes'])})
                dice = []
                for ev in shown:
                    rolls = ev.get('rolls') or []
                    dice.append(dict({'between': [username], 'expression': ev.get('expression') or f"{len(rolls)}d6", 'count': len(rolls),
                                      'modifier': 0, 'total': sum(rolls), 'damage': 0}, **ev, id=f"{prefix}X{first_x + len(dice)}"))
                file_data.append({'CrashMoveRecord': 'CrashMoveRecord', 'owner': username, 'maneuver': maneuver, 'path': move_spec,
                                  'kind': crash_plan.get('kind'), 'fishtail': crash_plan.get('fishtail'), 'notes': crash_plan['notes'],
                                  'damage': [{k: r.get(k) for k in ('owner', 'side', 'points', 'why', 'destroyed')} for r in crash_reports],
                                  'dice': dice})
                for d in dice:
                    print(f"[DICE] {d['id']}: {d['caption']}")
                if crash_reports or any(ev.get('kind') == 'vault' for ev in crash_events):
                    driver_hit_hazards(crash_reports, player_snapshot_paths(game_id), {username: speed_before}, file_data, latest)
                    crew_status_event(my_snap_path, username, speed_before, file_data, latest)

            # heights (heights.py): what this car can hit at its height - walls above it, decks it passes under, cars it flies over
            surfs = heights.surfaces(file_data)
            z_info = {}
            for o, pth in hc_paths_all(game_id).items():
                orec = read_snapshot(pth)[0] if pth and os.path.exists(pth) else None
                ocar = next((r for r in reversed(file_data) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == o), None)
                if orec is not None and ocar is not None:
                    z_info[o] = (heights.car_z(orec, ocar, surfs), heights.vehicle_height(orec))
            my_z, my_h = z_info.get(username, (0.0, 0.375))
            start_surface = heights.ground_at((start_x * MAP_GRID + CAR_HALF_W, start_y * MAP_GRID + CAR_HALF_H), my_z, surfs)[1] if surfs else None
            solid = heights.solid_records(file_data, username, my_z, my_h, surfs, z_info,
                                          on_ramp=bool(start_surface and start_surface['kind'] == 'ramp'))
            res = resolve_move(solid, start_x, start_y, start_h, move_spec,
                               mover=username, dm=car_dm_map(game_id))
            print(f"[COLLISION] {username} {maneuver}: collided={res['collided']} conforming={res['conforming']} "
                  f"stop={res['stop_fraction']} pushed="
                  f"{[(p['owner'], round(p['dx_px'], 2), round(p['dy_px'], 2)) for p in res['pushed']]} "
                  f"note={res['note']!r}")
            # Cars still in contact from an earlier collision between them are not in a new collision (rulebook p.19):
            # the struck car is still conformed out of the way below, but there is no new damage, dice or speed change.
            for i in res['impacts']:
                if i.get('continuing'):
                    print(f"[COLLISION] {username} -> {i['owner']}: still in contact from an earlier collision; conformed, not a new collision")
            new_res = new_collisions_only(res)

            # the moving car
            end = res['end']
            car = file_data[orig_idx]
            car['local_starting_x_qty'] = float(end['x'])
            car['local_starting_y_qty'] = float(end['y'])
            car['orientation'] = int(round(end['orientation'])) % 360
            car['heading'] = car['orientation']

            # every car it forced to conform (res['pushed'] holds the new position; it has to be written here)
            for p in res['pushed']:
                other = file_data[p['index']]
                other['local_starting_x_qty'] = float(p['end']['x'])
                other['local_starting_y_qty'] = float(p['end']['y'])
                other['orientation'] = int(round(p['end']['orientation'])) % 360     # a T-bone pivots the struck car
                other['heading'] = other['orientation']

            # speed changes from the impact(s): sideswipe none; t-bone halves the mover; rear-end averages
            # both cars; head-on takes the average off both (the slower car can go negative)
            speeds = {r['owner']: r.get('current_speed', 0) for r in file_data if r.get('CarPosition') == 'CarPosition'}
            new_speeds, speed_changes = apply_speed_changes(new_res['impacts'], username, speeds)
            for r in file_data:
                if r.get('CarPosition') == 'CarPosition' and r.get('owner') in new_speeds:
                    r['current_speed'] = new_speeds[r['owner']]
            for c in speed_changes:
                print(f"[SPEED] {c['owner']}: {c['before']} -> {c['after']} mph ({c['type']} with {c['with']})")

            # the copy of each car's speed inside the movement queue (the "your turn" dialog shows it) follows too
            for qp in queue_entry['players']:
                if qp['username'] in new_speeds:
                    qp['speed'] = new_speeds[qp['username']]

            # collision damage: the dice come from the SPEED_CONTROL 'ram' column for the collision's net speed (200 mph = 35d);
            # the same damage goes to each car, on the side that was hit, into each player's own snapshot.
            # The rolls are kept in the CollisionRecord so every client can show them in the dice window.
            # A failure here is reported but never undoes the move.
            collided = new_res['collided']
            if collided:
                try:
                    first_id = 1 + sum(len(r.get('dice') or []) for r in file_data if r.get('CollisionRecord'))      # C1, C2, ... within this phase file
                    snap_paths = player_snapshot_paths(game_id)
                    ramplates = {u for u, pth in snap_paths.items() if os.path.exists(pth) and ramplate_working(read_snapshot(pth)[0] or {})}
                    orders, dice_events = collision_damage_orders(new_res, username, speeds, first_id=first_id,   # `speeds` are the speeds BEFORE the collision changed them
                                                                  id_prefix=f"{os.path.splitext(latest)[0]}-",  # 'T1P3M-C1': unique through the whole game
                                                                  ramplates=ramplates)                      # cars whose front carries a ramplate that still works
                    for ev in dice_events:
                        print(f"[DICE] {ev['id']}: {ev['caption']}")
                    damage_reports = apply_damage_orders(snap_paths, orders, phase_file=latest, file_data=file_data)
                    for rep in damage_reports:
                        print(f"[DAMAGE] {rep['owner']} {rep['side']}: {rep['points']} pts ({rep['why']})"
                              + (f" - {rep['skipped']}" if rep.get('skipped') else f" -> internal={rep['went_internal']}, through={rep.get('passed_through', 0)} to {rep.get('exit_side')}, lost={rep['lost']}, destroyed={rep['destroyed']}"))

                    # debris and obstacles thrown by the damage (10-19 points this phase: debris; 20 or more: an obstacle)
                    place_damage_counters(damage_reports, file_data, latest)
                    driver_hit_hazards(damage_reports, snap_paths, speeds, file_data, latest)
                except Exception as dmg_err:
                    traceback.print_exc()
                    print(f"[DAMAGE ERROR] {dmg_err}")

            if collided:
                speed = speed_before
                file_data.append({
                    'CollisionRecord': 'CollisionRecord', 'owner': username,
                    'round': queue_entry.get('round', 1), 'phase': queue_entry.get('phase', 1),
                    'maneuver': maneuver, 'speed': speed,
                    'ram': dice_events[0]['expression'] if dice_events else get_speed_control(speed)['ram'],      # the dice expression the collision was rolled at
                    'dice': dice_events,
                    'angle': res['angle'], 'head_on': res['head_on'], 'conformed': res['conformed'],
                    'sideswipe': res['sideswipe'], 'rotation': res['rotation'],
                    'conforming': res['conforming'], 'pushed': [p['owner'] for p in res['pushed']],
                    'impacts': [{k: i[k] for k in ('owner', 'type', 'conformed', 'angle')} for i in new_res['impacts']],
                    'continued_contact': [i['owner'] for i in res['impacts'] if i.get('continuing')],
                    'pivoted': {p['owner']: p['rotation'] for p in res['pushed'] if p.get('direction') == 'pivot'},
                    'speed_changes': speed_changes,
                    'damage': damage_reports,
                    'stop_fraction': res['stop_fraction'], 'hits': res['hits'],
                    'note': res['note'], 'resolved': bool(damage_reports)})

            hc_paths = player_snapshot_paths(game_id)

            # dropped weapons the car met (mines, spikes, oil, flaming oil, ice, paint, flame clouds - dropped.py): their surfaces
            # count for this phase's maneuver (oil +D2, ice +D4), so this comes before the bend's control roll
            try:
                dropped.apply_move(hc_paths, username, file_data, (start_x, start_y, start_h),
                                   move_path(start_x, start_y, start_h, move_spec, res), latest, speed_before, travel_heading=start_h)
                for p in res['pushed']:
                    st = p['start']
                    dropped.apply_move(hc_paths, p['owner'], file_data, (float(st['x']), float(st['y']), float(st['orientation'])),
                                       pushed_path(p), latest, int(float(speeds.get(p['owner'], 0) or 0)))
            except Exception as dw_err:
                traceback.print_exc()
                print(f"[DROPPED ERROR] {dw_err}")
            # pedestrians in the car's path are run over (pedestrians.py)
            try:
                run_over_pedestrians(game_id, username, file_data, latest, (start_x, start_y, start_h),
                                     move_path(start_x, start_y, start_h, move_spec, res), speed_before, reverse)
            except Exception as ped_err:
                traceback.print_exc()
                print(f"[PEDESTRIAN ERROR] {ped_err}")
            # heights: the car follows ramps and platforms; off an edge or the top of a ramp it is in the air (heights.after_move)
            try:
                if surfs and my_snap_path:
                    hrec, hwr = read_snapshot(my_snap_path)
                    if hrec is not None and not hrec.get('air'):
                        hrec.setdefault('z', my_z)
                        car_end = next((r for r in reversed(file_data) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == username), {})
                        hres = heights.after_move(hrec, car_end, move_path(start_x, start_y, start_h, move_spec, res),
                                                  float(start_h) + (180 if reverse else 0), speed_before, surfs,
                                                  vehicle.kind(hrec), vehicle.is_reversed_trike(hrec))
                        write_snapshot(my_snap_path, hrec, hwr)
                        if hres['events']:
                            record_side_events(file_data, latest, [{'kind': 'height', 'rolls': [], 'between': [username],
                                                                    'caption': f"{username} {e}"} for e in hres['events']], 'heights', username)
                        if hres['speed_lost']:
                            handling_rules.apply_speed_delta(file_data, username, -hres['speed_lost'])
                        for d_edge in hres['hazards']:
                            handling_event(my_snap_path, username, d_edge, 'hazard', speed_before, 'a wheel over an edge', file_data, latest)
            except Exception as h_err:
                traceback.print_exc()
                print(f"[HEIGHTS ERROR] {h_err}")

            # the driver's maneuver: its D (rulebook pp.9-11; +1 in reverse, +2 for a substitute driver), then a control roll
            # (Crash Table 1 if control is lost); then what it leaves behind (maneuver_aftermath). Not when a crash result moved the car.
            try:
                driver_moved = not (crash_plan and crash_plan.get('forced'))
                d_man = maneuvers.difficulty(maneuver, speed_before, reverse) if driver_moved else 0
                lost_man = False
                if d_man > 0:
                    extra_d = maneuver_extra_difficulty(my_snap or {})
                    if extra_d and my_snap is not None:              # a substitute driver who steers may not fire this turn
                        steer_rec, steer_wrapped = read_snapshot(my_snap_path)
                        if steer_rec is not None:
                            steer_rec['sub_steered_turn'] = int(queue_entry.get('round', 1))
                            write_snapshot(my_snap_path, steer_rec, steer_wrapped)
                    tstop = maneuvers.parse(maneuver)['kind'] == 'tstop'
                    ctl = handling_event(hc_paths.get(username), username, d_man + extra_d, 'maneuver', speed_before,
                                         f"{maneuver} {maneuvers.parse(maneuver)['kind']}" + (' in reverse' if reverse else '')
                                         + (f" (+D{extra_d}: substitute driver)" if extra_d else ''), file_data, latest,
                                         travel_heading=(start_h + 180) % 360 if reverse else start_h,
                                         crash_extra=-(-speed_before // 20) if tstop else 0)
                    lost_man = bool(ctl and ctl.get('lost_control'))
                if driver_moved:
                    maneuver_aftermath(hc_paths.get(username), username, maneuver, reverse, speed_before, start_h, lost_man, file_data, latest)
                # the second half of a bootlegger, a controlled skid's tire damage, and each inch of a T-stop
                if crash_plan and crash_plan.get('kind') in ('bootleg', 'tstop', 'skid'):
                    used = crash_plan.get('entries') or []
                    if crash_plan['kind'] == 'bootleg':
                        handling_rules.apply_speed_delta(file_data, username, -speed_before)
                        record_side_events(file_data, latest, [{'kind': 'bootleg', 'rolls': [], 'between': [username],
                                                                'caption': f"{username} completes the bootlegger reverse and stops"}],
                                           'bootlegger reverse', username)
                    elif crash_plan['kind'] == 'tstop':
                        tstop_after_move(hc_paths.get(username), username, 0.5 if maneuvers.is_half(maneuver) else 1.0, speed_before,
                                         file_data, latest)
                    else:
                        tire = max([int(e.get('tire', 0)) for e in used if e.get('controlled')] or [0])
                        if tire:
                            tire_wear(hc_paths.get(username), username, tire, 'controlled skid', speed_before, file_data, latest)
            except Exception as hc_err:
                traceback.print_exc()
                print(f"[HANDLING ERROR] maneuver: {hc_err}")

            # a collision is a hazard for each car in it (rulebook pp.17-18): 1 per 10 mph of speed change, rounded up (a sideswipe:
            # per 10 mph of swipe speed), at least D1; the control roll is made at the speed the car had before the collision
            try:
                if collided:
                    for imp in new_res['impacts']:
                        other = imp['owner']
                        for car_owner, partner in ((username, other), (other, username)):
                            if imp['type'] == 'sideswipe':
                                ev = next((e for e in dice_events if e.get('between') == [username, other]), None)
                                d = math.ceil(float(ev['net_speed']) / 10) if ev else 1
                            else:
                                ch = next((c for c in speed_changes if c['owner'] == car_owner and c['with'] == partner), None)
                                d = math.ceil(abs(float(ch['before']) - float(ch['after'])) / 10) if ch else 1
                            if car_owner == username:
                                travel = start_h
                            else:
                                push = next((p for p in res['pushed'] if p['owner'] == car_owner), None)
                                travel = float(push['start']['orientation']) if push else None
                            handling_event(hc_paths.get(car_owner), car_owner, max(1, d), 'hazard',
                                           speeds.get(car_owner, 0), f"{imp['type']} collision with {partner}", file_data, latest,
                                           travel_heading=travel)
            except Exception as hc_err:
                traceback.print_exc()
                print(f"[HANDLING ERROR] collision: {hc_err}")

            # debris and obstacles the car drove over (rulebook p.19): 1d-3 to each tire, and a D1 (debris) or D3 (obstacle)
            # hazard with a control roll. A counter the car started the move on, or produced itself and has not yet left, does nothing.
            # A car the collision pushed or turned is checked along the path it was dragged.
            try:
                road_hazards_for_move(hc_paths.get(username), username, file_data, counters_before,
                                      (start_x, start_y, start_h), move_spec, res, latest)
                for p in res['pushed']:
                    st = p['start']
                    road_hazards_for_move(hc_paths.get(p['owner']), p['owner'], file_data, counters_before,
                                          (float(st['x']), float(st['y']), float(st['orientation'])), None, None, latest,
                                          path=pushed_path(p), how='is dragged over')
            except Exception as hz_err:
                traceback.print_exc()
                print(f"[HAZARD ERROR] {hz_err}")
        else:
            print(f"[CONFIRM_MOVE] no CarPosition found for {username}; the queue advances but nothing moves")

        # The preview has been used up
        ACTIVE_PREVIEWS.pop(cache_key, None)

        # ── 5. ADVANCE THE QUEUE ──
        player['moved_this_segment'] = True

        move_record = {
            'MoveRecord': 'MoveRecord',
            'username': username,
            'maneuver': maneuver,
            'path': move_spec if orig_car is not None else maneuver,
            'phase': queue_entry['phase'],
            'round': queue_entry['round'],
            'timestamp': datetime.now().isoformat()
        }

        # Movement used up -> done; more to go -> this player may move again (their next turn comes round)
        if float(player['remaining']) <= 0.0:
            player['done'] = True
            player['moved_this_segment'] = True
        else:
            player['done'] = False
            player['moved_this_segment'] = False

        all_phase_done = all(p['done'] for p in queue_entry['players'])
        queue_entry['game_name'] = queue_entry.get('game_name', 'Hammer Downs Arena')
        queue_entry['turn_count'] = queue_entry.get('turn_count', 1)

        save_destination = filepath

        if all_phase_done:
            queue_entry['complete'] = True
            queue_entry['current_system_subphase'] = 'Combat'
            for p in queue_entry['players']:
                p['moved_this_segment'] = False

            active_cars = [r for r in file_data if r.get('CarPosition') == 'CarPosition']
            if active_cars:
                fastest_car = max(active_cars, key=lambda c: int(float(c.get('current_speed', 0))))
                queue_entry['active_player_turn'] = fastest_car.get('owner', 'Player 1')
            else:
                queue_entry['active_player_turn'] = 'Combat Phase Open'

            # The combat phase gets its own file
            current_turn = queue_entry.get('round', 1)
            current_phase = queue_entry.get('phase', 1)
            combat_filename = f"T{current_turn}P{current_phase}C.txt"
            save_destination = os.path.join(game_dir, combat_filename)
            print(f"[ENGINE SHIFT] Phase complete. Elevating track to: {combat_filename}")
            try:                                     # cars in the air fall a phase, and may land (heights.phase_end)
                heights.phase_end(game_dir, file_data, latest)
            except Exception as h_err:
                traceback.print_exc()
                print(f"[HEIGHTS ERROR] phase end: {h_err}")
            auto_drop_combat(game_dir, file_data, combat_filename)     # dropped weapons on automatic fire in the combat part of the phase
        else:
            queue_entry['complete'] = False
            queue_entry['current_system_subphase'] = 'Movement'
            next_mover = next((p for p in queue_entry['players'] if not p['done']), player)
            queue_entry['active_player_turn'] = next_mover['username'] if next_mover else username

        # Put the updated queue back and save
        for idx, entry in reversed(list(enumerate(file_data))):
            if entry.get('MovementQueue') == 'MovementQueue':
                file_data[idx] = queue_entry
                break
        saved = write_game_file(save_destination, file_data)
        print(f"[SAVE] {os.path.abspath(save_destination)} saved={saved} exists={os.path.exists(save_destination)} "
              f"records={len(file_data)}")
        if not saved or not os.path.exists(save_destination):
            return jsonify({'error': f'Could not save {os.path.basename(save_destination)}; see the server terminal.'}), 500

        return jsonify({'message': f'{username} moved: {maneuver}',
                        'queue': queue_entry,
                        'move_record': move_record,
                        'collision': collided,
                        'speed_changes': speed_changes,
                        'damage': damage_reports,
                        'dice': dice_events,
                        'phase_complete': queue_entry['complete']}), 200

    except Exception as e:
        traceback.print_exc()
        print(f'Error confirming move segment: {e}')
        return jsonify({'error': 'Failed to confirm move updates.'}), 500

@app.route('/resolve_control_check', methods=['POST'])
@login_required
def api_resolve_control_check():
    """
    Resolve a control check for a player at a given speed.
    The die roll is provided by the client (or can be rolled server-side).

    POST body:
        game_id  : the current game
        speed    : current vehicle speed in mph
        die_roll : the player's die roll (optional — if omitted, server rolls)
    """
    data     = request.get_json()
    game_id  = data.get('game_id',  '').strip()
    speed    = data.get('speed',    0)
    die_roll = data.get('die_roll', None)

    if not game_id:
        return jsonify({'error': 'game_id is required'}), 400

    # If client didn't supply a roll, roll server-side
    if die_roll is None:
        die_roll = roll_d6()

    result = resolve_control_check(int(speed), int(die_roll))
    result['speed']    = speed
    result['die_roll'] = die_roll

    return jsonify(result), 200

@app.route('/get_speed_table', methods=['GET'])
@login_required
def get_speed_table():
    """Serve both lookup tables as JSON for client-side display."""
    return jsonify({
        'speed_control':    SPEED_CONTROL,
        'control_columns':  CONTROL_COLUMNS,
        'control_table':    {
            f'{k[0]}-{k[1]}': v for k, v in CONTROL_TABLE.items()
        }
    }), 200

@app.route('/get_movement_queue/<game_id>', methods=['GET'])
@login_required
def get_movement_queue(game_id):
    """
    Return the current MovementQueue entry from the most recent
    movement phase file for this game.
    """
    try:
        game = db.get_game(game_id)
        if not game:
            return jsonify({'error': 'Game not found'}), 404

        game_dir = game_dir_path(game_id)
        if not os.path.isdir(game_dir):
            return jsonify({'error': 'No active game state directory found'}), 404

        all_files = os.listdir(game_dir)
        game_files = sorted(
            [f for f in all_files if re.match(r'^T\d+P', f) and f.endswith('.txt')],
            key=lambda f: (
                int(re.search(r'T(\d+)', f).group(1))
                if re.search(r'T(\d+)', f) else 0
            )
        )

        movement_file = None
        for f in reversed(game_files):
            if re.search(r'T\d+P[1-5]M\.txt$', f, re.IGNORECASE):
                movement_file = f
                break

        if not movement_file:
            return jsonify({'error': 'No movement phase file found'}), 404

        filepath = os.path.join(game_dir, movement_file)
        data = read_game_file(filepath)

        for entry in data:
            if entry.get('MovementQueue') == 'MovementQueue':
                return jsonify({
                    'queue':    entry,
                    'filename': movement_file
                }), 200

        return jsonify({'error': 'No movement queue found in file'}), 404

    except Exception as e:
        print(f'Error getting movement queue: {e}')
        return jsonify({'error': 'Failed to get movement queue'}), 500

@app.route('/check_my_turn/<game_id>', methods=['GET'])
@login_required
def check_my_turn(game_id):
    """
    Check whether it is currently the logged-in player's turn to move.
    Returns the queue state and whether it's this player's turn.
    Used by both polling (ReJoin) and the manual Check Turn button.
    """
    try:
        game = db.get_game(game_id)
        if not game:
            return jsonify({'error': 'Game not found'}), 404

        game_dir = game_dir_path(game_id)
        if not os.path.isdir(game_dir):
            return jsonify({
                'is_my_turn':   False,
                'phase_active': False,
                'message':      'No active movement phase'
            }), 200

        game_files = [f for f in os.listdir(game_dir) if re.match(r'^T\d+P', f) and f.endswith('.txt')]

        movement_file = None
        for f in sorted(game_files, reverse=True):
            if re.search(r'T\d+P[1-5]M\.txt$', f, re.IGNORECASE):
                movement_file = f
                break

        if not movement_file:
            return jsonify({
                'is_my_turn':    False,
                'phase_active':  False,
                'message':       'No active movement phase'
            }), 200

        filepath = os.path.join(game_dir, movement_file)
        data = read_game_file(filepath)

        queue_entry = next(
            (e for e in data if e.get('MovementQueue') == 'MovementQueue'),
            None
        )

        if not queue_entry or queue_entry.get('complete'):
            return jsonify({
                'is_my_turn':   False,
                'phase_active': False,
                'message':      'Movement phase complete'
            }), 200

        username = session['username']
        players = queue_entry.get('players', [])

        # Find the first non-done player — that's who should move next
        current = next((p for p in players if not p['done']), None)

        is_my_turn = current is not None and current['username'] == username
        needs_input = is_my_turn and not (
            current.get('maneuvered') and current.get('full_remaining', 0) > 0
        )

        return jsonify({
            'is_my_turn':      is_my_turn,
            'needs_input':     needs_input,
            'phase_active':    True,
            'phase':           queue_entry['phase'],
            'current_mover':   current['username'] if current else None,
            'queue':           queue_entry,
            'filename':        movement_file,
            'phase_complete':  queue_entry.get('complete', False)
        }), 200

    except Exception as e:
        print(f'Error checking turn: {e}')
        return jsonify({'error': 'Failed to check turn'}), 500

def build_and_write_movement_queue(game_id: str, game_name: str, phase: int, turn: int = 1) -> bool:


    filepath = os.path.join(game_dir_path(game_id), f'T{turn}P{phase}M.txt')
    if not os.path.exists(filepath):
        print(f'Phase file not found: {filepath}')
        return False
    data = read_game_file(filepath)
    if not data:
        return False

    players, seen = [], set()
    for entry in reversed(data):   # newest first, one entry per owner
        n = {str(k).replace(' ', ''): v for k, v in entry.items()}
        if n.get('CarPosition') == 'CarPosition' and n.get('owner') not in seen:
            seen.add(n.get('owner'))
            players.append({'username': n.get('owner', ''),
                'current_speed': int(float(n.get('current_speed', 0))),
                'position_number': n.get('player_number')})
    if not players:
        print(f'No CarPosition entries found in {filepath}')
        return False

    from game_tables import reflex_totals
    queue = build_movement_queue(players, phase, reflex_totals(game_dir_path(game_id)))
    queue['current_system_subphase'] = 'Movement'
    queue['game_name'] = game_name
    queue['turn_count'] = turn
    queue['round'] = turn
    queue['complete'] = False
    if queue.get('players'):
        queue['active_player_turn'] = queue['players'][0]['username']

    data = [e for e in data
            if e.get('MovementQueue') != 'MovementQueue' and e.get('CombatQueue') != 'CombatQueue']
    data.append(queue)
    data.append(build_combat_queue(players, game_dir_path(game_id)))
    return write_game_file(filepath, data)

def determine_game_subphase(file_list: list) -> str:
    """
    Analyzes a list of Car Wars turn files and returns either 'movement' or 'combat'
    based on the absolute latest chronological turn state.
    """
    latest_turn = -1
    latest_phase = -1
    latest_subphase = ""  # Will hold 'M', 'C', or '0'

    # Pattern to match T<numbers>P<numbers><optional letter>
    pattern = re.compile(r'^T(\d+)P(\d+)([M|C|EOT|E|]?)', re.IGNORECASE)

    for filename in file_list:
        match = pattern.match(filename)
        if not match:
            continue

        turn = int(match.group(1))
        phase = int(match.group(2))
        subphase = match.group(3).upper() if match.group(3) else '0'

        # 1. Check if this file belongs to a newer Turn
        # 2. Or if it's the same Turn, check if it's a newer Phase
        if (turn > latest_turn) or (turn == latest_turn and phase > latest_phase):
            latest_turn = turn
            latest_phase = phase
            latest_subphase = subphase

        # 3. If it's the exact same Turn and Phase, Combat ('C') supersedes
        #    Movement ('M') or Initialization ('0') for that specific phase block.
        elif turn == latest_turn and phase == latest_phase:
            if subphase == 'C':
                latest_subphase = 'C'
            elif subphase == 'M' and latest_subphase == '0':
                latest_subphase = 'M'

    # Return the clean human-readable indicator string
    if latest_subphase == 'C':
        return "Combat"
    return "Movement"

def reverse_options(game_id: str, username: str, current_speed: int) -> dict:
    """For the speed dialog: {'reverse': the car is going backwards, 'reverse_top': its reverse top speed (1/5 of top, rounded down
    to 5 mph), 'can_reverse': it may start backwards now (not a cycle, and at a standstill), 'can_forward': ditto forwards}."""
    path = player_snapshot_paths(game_id).get(username)
    rec = read_snapshot(path)[0] if path and os.path.exists(path) else None
    if not rec:
        return {'reverse': False, 'reverse_top': 0, 'can_reverse': False, 'can_forward': False}
    rtop = vehicle.reverse_top_speed(rec)
    still = int(current_speed or 0) == 0
    return {'reverse': bool(rec.get('reverse')), 'reverse_top': rtop,
            'can_reverse': still and rtop > 0 and not rec.get('reverse'), 'can_forward': still and bool(rec.get('reverse'))}


def get_car_speed_limits(game_id: str, username: str, htm=None):
    """(current_speed, top_speed, max_accel) or None. htm: True/False to work them out with the high-torque motors engaged or not
    (None: as the snapshot says)."""
    game_dir = game_dir_path(game_id)
    latest = GameEngine.latest_phase_file(game_dir)
    if not latest:
        return None
    recs = read_game_file(os.path.join(game_dir, latest))
    car = next((r for r in reversed(recs)
                if r.get('CarPosition') == 'CarPosition' and r.get('owner') == username), None)
    if not car:
        return None

    current = int(float(car.get('current_speed', 0)))
    top = int(float(car.get('top_speed', 90)))

    accel = 5
    player = next((p for p in db.get_game_players(game_id) if p['username'] == username), None)
    if player:
        snap = os.path.join(game_dir, f"player_{player['position_number']}_{player['design']}")
        if os.path.exists(snap):
            srec = GameEngine.read_game_file(snap)
            if srec:
                for key in ('acceleration', 'accel', 'max_accel'):   # GUESS: real key name unknown
                    if key in srec[0]:
                        accel = GameEngine.to_int(srec[0][key], default=5)
                        break
                if vehicle.top_speed(srec[0]) > 0:             # the design's top speed (the CarPosition's is only a placeholder)
                    top = int(vehicle.top_speed(srec[0]) // 5 * 5)          # speeds go in 5 mph steps: 87.5 allows 85
                if srec[0].get('reverse'):                          # in reverse: at most 1/5 of the top speed (rulebook p.11)
                    top = vehicle.reverse_top_speed(srec[0])
                engaged = srec[0].get('htm') if htm is None else htm
                if engaged and vehicle.has_htm(srec[0]):            # high-torque motors: +5 acceleration, top speed x 3/4
                    accel += vehicle.HTM_ACCEL
                    top = int(top * vehicle.HTM_TOP_SPEED // 5 * 5)
                accel, top = fire.engine_limits(srec[0], accel, top)   # no power plant or a dead gas engine: no acceleration;
                                                                    # transmission hits: -5 acceleration, -10 top speed each
    return current, top, accel

@app.route('/api/game_state/<game_id>')
def get_game_state(game_id):
    game_id = str(game_id).strip()
    username = session.get('username')
    game_dir = game_dir_path(game_id)
    if not os.path.isdir(game_dir):
        return jsonify({'success': False, 'error': 'Game session directory not found'}), 404

    try:
        latest = GameEngine.latest_phase_file(game_dir)
        m = re.match(r'^T(\d+)P(\d+)([MC]?)\.txt$', latest or '')
        if not m:
            return jsonify({'success': False, 'error': 'No tracking state files found'}), 404

        turn, phase, suffix = int(m.group(1)), int(m.group(2)), m.group(3)
        try:                                          # a player past the game's Action Time Limit is skipped (enforce_action_time_limit)
            if enforce_action_time_limit(game_id):
                latest = GameEngine.latest_phase_file(game_dir)
                m = re.match(r'^T(\d+)P(\d+)([MC]?)\.txt$', latest or '')
                turn, phase, suffix = int(m.group(1)), int(m.group(2)), m.group(3)
        except Exception:
            traceback.print_exc()
        if turn == 1:
            try:
                ensure_reflex_rolls(game_id)          # each driver's reflex roll, once, at the start of the game
            except Exception:
                traceback.print_exc()
        records = GameEngine.read_game_file(os.path.join(game_dir, latest))
        mq = next((r for r in reversed(records)
                   if r.get('MovementQueue') == 'MovementQueue'), {})
        pending = mq.get('speed_pending', [])

        # ── Safety net: nobody can move and nobody is choosing a speed, so close the phase ──
        if suffix == 'M' and mq and not pending and not mq.get('players') and not mq.get('complete'):
            print(f"[SAFETY NET] closing empty movement phase T{turn}P{phase}")
            latest = PhaseProgressionManager.resolve_empty_movement(game_dir, records)
            suffix = 'C'
            records = GameEngine.read_game_file(os.path.join(game_dir, latest))
            mq = next((r for r in reversed(records)
                       if r.get('MovementQueue') == 'MovementQueue'), {})

        if pending:
            mode = 'Speed Selection'
        elif suffix == 'C':
            mode = 'Combat'
        else:
            mode = 'Movement'

        active = username if mode == 'Combat' else mq.get('active_player_turn', '')

        speed_dialog = None
        if username in pending:
            lim = get_car_speed_limits(game_id, username)
            if lim:
                speed_dialog = {'current_speed': lim[0], 'top_speed': lim[1], 'max_accel': lim[2]}
                speed_dialog.update(reverse_options(game_id, username, lim[0]))
                spath_h = player_snapshot_paths(game_id).get(username)
                srec_h = read_snapshot(spath_h)[0] if spath_h and os.path.exists(spath_h) else None
                if srec_h and vehicle.has_htm(srec_h):              # high-torque motors: the dialog can switch them on or off
                    off, on = get_car_speed_limits(game_id, username, htm=False), get_car_speed_limits(game_id, username, htm=True)
                    speed_dialog.update(htm_available=True, htm=bool(srec_h.get('htm')), top_speed_off=off[1], max_accel_off=off[2],
                                        top_speed_on=on[1], max_accel_on=on[2])
                forced = forced_speed_for(game_id, username, lim[0])
                if forced:
                    speed_dialog.update(forced_change=forced[0], forced_reason=forced[1])
                else:
                    coast = engine_coast_for(game_id, username, lim[0])
                    if coast:                                # a dead engine: slow at least 5, or brake harder
                        speed_dialog.update(max_change=coast[0], max_change_reason=coast[1])

        return jsonify({
            'success': True,
            'current_file': latest,
            'phase_type': 'combat' if suffix == 'C' else 'movement',
            'data': records,
            'queue': mq,
            'speed_dialog': speed_dialog,
            'collision_rolls': collision_dice_for_client(game_id),   # dice the page animates once each (see showCollisionRolls)
            'my_car': my_car_status(game_id, username, records, latest),     # the logged-in player's own car (None for spectators): the My Car box
            'ticker_data': {
                'game_name': mq.get('game_name', 'Car Wars'),
                'turn': turn, 'phase': phase,
                'mode': mode, 'active_player': active,
            },
        }), 200
    except Exception as e: #pylint: disable=unused-variable
        traceback.print_exc()
        return jsonify({'success': False, 'error': 'Internal server loop calculation failure'}), 500

@app.route('/api/end_combat_subphase', methods=['POST'])
@login_required
def end_combat_subphase():
    """Force the game on to its next phase. Nothing in the page calls this; only the game's author may use it."""
    game_id = (request.get_json(silent=True) or {}).get('game_id')
    game = db.get_game(game_id) if game_id else None
    if not game:
        return jsonify({"success": False, "message": "No such game"}), 404
    if game.get('created_by') != session['username']:
        return jsonify({"success": False, "message": "Only the game's author can end a phase this way"}), 403

    success, log_msg = PhaseProgressionManager.advance_to_next_phase_or_turn(game_id)

    return jsonify({"success": success, "message": log_msg})

def weapon_base_to_hit(car_record: dict, weapon_id: str) -> int:
    """A weapon's own to-hit number from the design (self.label_sub_weapon_<n>_tohit, e.g. '6' for a flamethrower).
    weapon_id is a firing-dialog id: 'weapon-<n>-<unit>' (n counted from 0) or 'link-<n>' (its first member weapon). 7 if unknown."""
    wid = str(weapon_id or '')
    if wid.startswith('link-'):
        link = next((l for l in GameEngine.get_link_actions(car_record) if l['id'] == wid), None)
        members = [GameEngine._translate_row_id_to_position_id(m) for m in (link or {}).get('members', []) if str(m).startswith('weapon-')]
        wid = members[0] if members else ''
    m = re.match(r'^weapon-(\d+)-\d+$', wid)
    if m:
        try:
            return int(str(car_record.get(f"self.label_sub_weapon_{m.group(1)}_tohit", '')).strip())
        except ValueError:
            pass
    return 7


def compute_to_hit(game_id, username, weapon_id, target_owner, crew_id=None, target_part='body', automatic=False) -> dict:
    """The to-hit number for one shot: line of fire, fire arc, range and the other modifiers, from the newest positions.
    Returns {'possible': False, 'reason'} or {'possible': True, 'needed_roll', 'base_to_hit', 'modifiers', 'distance_inches', 'arc_facing',
    '_attacker', '_defender', '_car_record'} (the last three are for confirm_firing_action, which rolls the shot).
    target_part: what is aimed at (vehicle.target_parts: 'body', 'tire:<id>', 'turret', 'top', 'rider').
    automatic: a weapon on automatic (rulebook p.43) - not aimed: no gunner skill, targeting computer, specific target, sustained fire,
    and no penalty for the firer's own maneuvers or loss of control."""
    target_part = str(target_part or 'body')
    if not weapon_id:
        return ({"possible": False, "reason": "No weapon selected."})

    game_dir = game_dir_path(game_id)
    if not os.path.isdir(game_dir):
        return ({"possible": False, "reason": "Match room data not found."})

    game_files = sorted([f for f in os.listdir(game_dir) if re.match(r'^T\d+P', f) and f.endswith('.txt')])
    if not game_files:
        return ({"possible": False, "reason": "Match room data not found."})

    # latest_phase_file returns only the file NAME (e.g. 'T1P1C.txt'): it has to be joined to the game folder
    filepath = os.path.join(game_dir, GameEngine.latest_phase_file(game_dir=game_dir))
    records = GameEngine.read_game_file(filepath)

    # the newest CarPosition of each car (where it is now)
    attacker = next((r for r in reversed(records) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == username), None)
    defender = next((r for r in reversed(records) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == target_owner), None)
    # a pedestrian target (pedestrians.py): a stand-in CarPosition at his square, so the arcs, range and movement modifiers work
    ped_target = pedestrians.find(records, target_owner) if pedestrians.is_ped_id(target_owner) else None
    if ped_target is not None:
        if ped_target.get('owner') == username:
            return {"possible": False, "reason": "That is one of your own crew."}
        if ped_target.get('condition') == 'dead':
            return {"possible": False, "reason": f"{ped_target.get('title')} is already dead."}
        defender = pedestrians.as_car(ped_target, pedestrians.moved_this_turn(ped_target, pedestrians.turn_phase(os.path.basename(filepath))[0]))

    if not attacker or not defender:
        return ({"possible": False, "reason": "Chassis data records missing."})

    # PATCH (bug fix): weapon loadout (name, facing) lives in the
    # attacker's DESIGN SNAPSHOT, not their CarPosition record.
    # Position (ax, ay, orientation) correctly stays sourced from
    # CarPosition above, since that's the live/current position --
    # only the weapon lookup needs to switch sources. This mirrors
    # exactly how get_firing_dialog_data() already loads a player's
    # snapshot.
    players = db.get_game_players(game_id)
    player_entry = next((p for p in players if p['username'] == username), None)
    if not player_entry:
        return ({"possible": False, "reason": "You are not a player in this game."})

    position_number = player_entry.get('position_number')
    design = player_entry.get('design')
    if not position_number or not design:
        return ({"possible": False, "reason": "No design assigned for this player."})

    snapshot_filename = f"player_{position_number}_{design}"
    snapshot_path = os.path.join(game_dir, snapshot_filename)
    if not os.path.exists(snapshot_path):
        return ({"possible": False, "reason": f"Car snapshot file not found: {snapshot_filename}"})

    car_records = GameEngine.read_game_file(snapshot_path)
    if not car_records or not isinstance(car_records[0], dict):
        return ({"possible": False, "reason": "Car snapshot file is empty or malformed."})
    car_record = car_records[0]

    # PATCH: resolve the selected crew member's gunner skill so it
    # actually affects the to-hit roll -- previously
    # evaluate_attack_modifiers() read gunner_skill_level from the
    # CarPosition record, where that field never existed at all.
    gunner_skill = 0
    wounded_penalty = 0
    if crew_id:
        crew_roster = GameEngine.get_crew_roster(car_record)
        crew_member = next((m for m in crew_roster if m["id"] == crew_id), None)
        if crew_member is None:
            return ({"possible": False, "reason": f'"{crew_id}" is not a valid crew member for this vehicle.'})
        gunner_skill = crew_member["skill_gunner"]
        state_member = vehicle.crew_state_member(car_record, crew_id)
        if state_member is not None:
            state_member = _at_phase_start(state_member, state_member['id'], phase_start_values(records, username))
            if not vehicle.can_act(state_member):
                return {"possible": False, "reason": f"{crew_member['title']} is {vehicle.status_word(state_member)}."}
            wounded_penalty = vehicle.skill_penalty(state_member)          # a wounded crew member's skills are at -2

    # PATCH: resolve any installed Targeting Computer / SWC / Cyberlink
    # bonus that applies to this specific crew member + weapon
    # combination -- see get_targeting_computer_bonus for the full
    # rule set (position-wide vs single-weapon types, smart link
    # exclusion for SWC/HRSWC/Cyberlink).
    tc_bonus = 0
    if crew_id:
        tc_bonus = GameEngine.get_targeting_computer_bonus(car_record, crew_id, weapon_id)

    w_name, w_facing = GameEngine.get_weapon_facing_and_name(car_record, weapon_id)

    if w_name is None:
        return ({"possible": False, "reason": f'"{weapon_id}" is not a valid weapon/link for this vehicle.'})

    ax, ay = float(attacker['local_starting_x_qty']), float(attacker['local_starting_y_qty'])
    dx, dy = float(defender['local_starting_x_qty']), float(defender['local_starting_y_qty'])
    distance = math.hypot(dx - ax, dy - ay)

    # 1. Determine Pinpoint Weapon Mount Origin Coordinates
    w_x, w_y = CombatGeometryEngine.get_weapon_origin(ax, ay, float(attacker['orientation']), w_facing)

    # 2. Enforce Fire Arc Horizon Alignments
    target_arc = CombatGeometryEngine.determine_relative_arc(w_x, w_y, float(attacker['orientation']), dx, dy)
    if w_facing not in ('Top', target_arc):
        return ({"possible": False, "reason": f"Target in your {target_arc} arc, weapon faces {w_facing}."})

    # 3. Ray-Cast Line-of-Sight Checks
    if CombatGeometryEngine.is_line_of_sight_blocked((w_x, w_y), (dx, dy), records):
        return ({"possible": False, "reason": "Line of Sight blocked by map barrier."})

    # what is aimed at: the target's own side that faces the weapon decides which tires can be seen
    target_snap_path = player_snapshot_paths(game_id).get(target_owner)
    target_record = read_snapshot(target_snap_path)[0] if target_snap_path and os.path.exists(target_snap_path) else None
    facing_side = CombatGeometryEngine.determine_relative_arc(dx, dy, float(defender['orientation']), w_x, w_y).lower()
    parts = {p['id']: p for p in vehicle.target_parts(target_record or {}, facing_side)}
    if ped_target is not None:
        parts = {'body': {'id': 'body', 'label': 'Pedestrian', 'modifier': 0}}
    if target_part not in parts:
        return {"possible": False, "reason": f"You cannot aim at that part of {target_owner} from its {facing_side}."}
    if automatic and target_part != 'body':
        return {"possible": False, "reason": "A weapon on automatic cannot aim at a specific target."}

    # 4. Sum up table target modifications profiles
    weapon_mock = {"name": w_name, "facing": w_facing}
    # PATCH: pass a COPY of attacker with gunner_skill_level filled
    # in -- attacker itself stays unmodified (it's a CarPosition
    # record, not something we want to silently mutate).
    attacker_for_modifiers = dict(attacker)
    attacker_for_modifiers['gunner_skill_level'] = gunner_skill
    mods = CombatModifiersEngine.evaluate_attack_modifiers(attacker_for_modifiers, defender, weapon_mock, "Chassis", distance)
    # PATCH: Targeting Computer / SWC / Cyberlink bonus, added
    # separately rather than through evaluate_attack_modifiers' old
    # computer_type check -- see note below.
    mods += tc_bonus

    # Movement and facing (rulebook p.39): the target's speed band, counted by where each car is in the other's arcs;
    # +1 for a target or a firer that is not moving; a car is -1 to hit from its front or rear
    movement = CombatModifiersEngine.movement_modifiers(attacker, defender)
    # target size from the target's design (rulebook p.39): a car -1 from its front or rear, compact/subcompact -1, cycles, trikes.
    # A specific target (tire, turret, a trike's top, a cycle's rider) adds its own modifier: all modifiers are cumulative (the rulebook's
    # example: the tire (-3) of a cycle (-2) at night (-3)).
    movement = list(movement) + (pedestrians.target_modifiers(ped_target) if ped_target is not None
                                 else vehicle.size_modifiers(target_record or {}, CombatModifiersEngine.firer_arcs_of(attacker, defender)))
    if parts[target_part]['modifier']:
        movement = list(movement) + [(f"aimed at the {parts[target_part]['label'].lower()}", parts[target_part]['modifier'])]
    if wounded_penalty:
        movement.append(("gunner wounded", wounded_penalty))
    # smoke, paint, flame clouds and burning oil between the weapon and the target: -1 per 1/2" of cloud; lasers cannot fire through
    cloud_mod, cloud_blocks, cloud_why = dropped.line_of_fire((ax + CAR_HALF_W / MAP_GRID, ay + CAR_HALF_H / MAP_GRID),
                                                             (dx + CAR_HALF_W / MAP_GRID, dy + CAR_HALF_H / MAP_GRID),
                                                             records, os.path.basename(filepath))
    if cloud_blocks and vehicle.is_laser(w_name):
        return {"possible": False, "reason": f"A laser cannot fire through {', '.join(cloud_why)}."}
    if cloud_mod:
        movement.append((f"firing through {', '.join(cloud_why)}", cloud_mod))
    paint = dropped.painted_penalty(car_record, int(re.match(r'^T(\d+)', os.path.basename(filepath)).group(1)) if re.match(r'^T(\d+)', os.path.basename(filepath)) else 0)
    if paint:
        movement.append(("paint on the windows", paint))
    game_cond = conditions.load(game_dir)
    if dropped.on_oil(car_record, os.path.basename(filepath)) or conditions.on_bad_road(game_cond):
        movement.append(("firing while on oil, gravel or a bad road", -1))
    vis, vis_why = conditions.visibility_modifier(game_cond)
    if vis:
        movement.append((vis_why, vis))
    mods += sum(m for _, m in movement)

    # lost control this turn (Crash Tables): -3 or -6 to any further aimed fire, or none at all
    turn_now = int(re.match(r'^T(\d+)', os.path.basename(filepath)).group(1)) if re.match(r'^T(\d+)', os.path.basename(filepath)) else 0
    phase_now = (re.match(r'^T\d+P\d+', os.path.basename(filepath)) or [''])[0]
    if not automatic:
        # a maneuver or hazard in this phase: its D comes off the to-hit roll (rulebook p.39)
        d_phase = handling_rules.phase_difficulty(car_record, phase_now)
        if d_phase > 0:
            movement = list(movement) + [("maneuver/hazard this phase", -int(math.ceil(d_phase)))]
            mods += -int(math.ceil(d_phase))
        # sustained fire: the same weapon at the same target in consecutive turns
        sus = sustained_bonus(car_record, action_state_ids(car_record, weapon_id), f"{target_owner}|{target_part}", turn_now)
        if sus:
            movement = list(movement) + [("sustained fire", sus)]
            mods += sus
    if not automatic and ((car_record.get('crash_motion') or {}).get('kind') == 'tstop'
                          or any(e.get('kind') == 'bootleg' for e in car_record.get('pending_crash') or [] if isinstance(e, dict))):
        return {"possible": False, "reason": "Your car is in a T-stop or bootlegger reverse: no aimed fire until it stops."}
    penalty = car_record.get('fire_penalty') or {}
    if penalty.get('turn') == turn_now and not automatic:
        if penalty.get('no_fire'):
            return {"possible": False, "reason": "No more aimed fire this turn (a loss of control, a 1-inch controlled skid, a bootlegger or a T-stop)."}
        if penalty.get('modifier'):
            movement = list(movement) + [("lost control or skidding this turn", int(penalty["modifier"]))]
            mods += int(penalty['modifier'])

    # The weapon's own to-hit number is the base (a machine gun 7, a flamethrower 6 - rulebook p.39); 7 if the design does not say
    base = weapon_base_to_hit(car_record, weapon_id)
    needed_roll = base - mods
    range_mod = CombatModifiersEngine.calculate_range_modifier(distance)
    breakdown = [(f"base to-hit for {w_name}", base), (f'range {distance:.1f}"', range_mod)]
    if gunner_skill:
        breakdown.append(("gunner skill", gunner_skill))
    other = mods - range_mod - gunner_skill - tc_bonus - sum(m for _, m in movement)
    if other:
        breakdown.append(("other modifiers", other))
    if tc_bonus:
        breakdown.append(("targeting computer", tc_bonus))
    breakdown.extend(movement)
    breakdown_text = '; '.join(f"{why} {m}" if i == 0 else f"{why} {m:+d}" for i, (why, m) in enumerate(breakdown))
    breakdown_text += f" => needs {needed_roll}+ (a 2 always misses)"
    if needed_roll > 12:                                  # 13 or more after all modifiers: it cannot hit
        return {"possible": False, "reason": f"Needs {needed_roll} or better on 2d6: this shot cannot hit.",
                "needed_roll": needed_roll, "distance_inches": round(distance, 1), "arc_facing": target_arc,
                "breakdown": breakdown, "breakdown_text": breakdown_text}
    needed_roll = max(2, needed_roll)                     # (a roll of 2 always misses, whatever is needed)

    return {
        "possible": True,
        "needed_roll": needed_roll,
        "base_to_hit": base,
        "modifiers": mods,
        "breakdown": breakdown,                       # [(why, value), ...]: the base, then each modifier
        "breakdown_text": breakdown_text,
        "distance_inches": round(distance, 1),
        "arc_facing": target_arc,
        "target_part": target_part, "target_side": facing_side,
        # for confirm_firing_action, which rolls the shot (jsonify-safe, but the route leaves them out)
        "_attacker": attacker, "_defender": defender, "_car_record": car_record,
    }


def target_parts_for(game_id, username, weapon_id, target_owner) -> list:
    """The parts of target_owner's vehicle that username's weapon could aim at, from where both cars are now (vehicle.target_parts)."""
    if pedestrians.is_ped_id(target_owner):
        return [{'id': 'body', 'label': 'Pedestrian', 'modifier': 0}]
    try:
        game_dir = game_dir_path(game_id)
        records = GameEngine.read_game_file(os.path.join(game_dir, GameEngine.latest_phase_file(game_dir=game_dir)))
        attacker = next((r for r in reversed(records) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == username), None)
        defender = next((r for r in reversed(records) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == target_owner), None)
        paths = player_snapshot_paths(game_id)
        if not attacker or not defender or not paths.get(username) or not paths.get(target_owner):
            return [{'id': 'body', 'label': 'Vehicle', 'modifier': 0}]
        own = read_snapshot(paths[username])[0]
        _, w_facing = GameEngine.get_weapon_facing_and_name(own, weapon_id) if weapon_id else (None, 'Front')
        w_x, w_y = CombatGeometryEngine.get_weapon_origin(float(attacker['local_starting_x_qty']), float(attacker['local_starting_y_qty']),
                                                          float(attacker['orientation']), w_facing or 'Front')
        side = CombatGeometryEngine.determine_relative_arc(float(defender['local_starting_x_qty']), float(defender['local_starting_y_qty']),
                                                           float(defender['orientation']), w_x, w_y).lower()
        return vehicle.target_parts(read_snapshot(paths[target_owner])[0], side)
    except Exception:
        traceback.print_exc()
        return [{'id': 'body', 'label': 'Vehicle', 'modifier': 0}]


@app.route('/api/game/conditions', methods=['GET', 'POST'])
@login_required
def game_conditions():
    """GET ?game_id=: the game's weather, road surface and light (conditions.py). POST {game_id, weather, surface, light}: the game's
    creator changes them; they are copied into every player's snapshot for the handling rules."""
    data = request.get_json(silent=True) or {}
    game_id = str(data.get('game_id') or request.args.get('game_id') or '').strip()
    game_dir = game_dir_path(game_id)
    if not game_id or not os.path.isdir(game_dir):
        return jsonify({'error': 'Game not found'}), 404
    cond = conditions.load(game_dir)
    if request.method == 'POST':
        game = db.get_game(game_id) if hasattr(db, 'get_game') else None
        creator = (game or {}).get('created_by')
        if creator and creator != session['username']:
            return jsonify({'error': 'Only the player who created the game can change its conditions.'}), 403
        cond = conditions.save(game_dir, {**cond, **{k: data[k] for k in ('weather', 'surface', 'light') if k in data}})
        for owner, path in player_snapshot_paths(game_id).items():
            if path and os.path.exists(path):
                rec, wrapped = read_snapshot(path)
                if rec is not None:
                    rec['conditions'] = cond
                    write_snapshot(path, rec, wrapped)
        print(f"[CONDITIONS] {game_id}: {conditions.describe(cond)}")
    return jsonify({'conditions': cond, 'description': conditions.describe(cond),
                    'options': {'weather': list(conditions.WEATHER), 'surface': list(conditions.SURFACE), 'light': list(conditions.LIGHT)}}), 200


@app.route('/api/calculate_live_to_hit', methods=['POST'])
@login_required
def calculate_live_to_hit():
    """
    Parses live vector distance coordinates, runs Line-of-Sight blocking checks,
    and returns exact 2D6 targeting requirements matching official rulesets (see compute_to_hit).
    """
    data = request.get_json() or {}
    result = compute_to_hit(data.get('game_id'), session['username'], data.get('weapon_id'),
                            data.get('target_owner'), data.get('crew_id'), data.get('target_part') or 'body')
    if data.get('want_parts'):
        result['target_parts'] = target_parts_for(data.get('game_id'), session['username'], data.get('weapon_id'), data.get('target_owner'))
    return jsonify({k: v for k, v in result.items() if not k.startswith('_')})

@app.route('/render_game_file/<game_id>/<filename>', methods=['GET'])
def render_game_file(game_id, filename):
    filename = os.path.basename(filename)
    map_path = os.path.join(game_dir_path(game_id), filename)

    if not os.path.exists(map_path):
        return jsonify({'error': 'Target game file not found'}), 404

    try:
        # 1. Read the clean persistent game file into memory as text
        with open(map_path, 'r', encoding='UTF-8') as f:
            base_file_content = f.read()

        if base_file_content and not base_file_content.endswith('\n'):
            base_file_content += '\n'

        # 2. THE COMMUNICATOR: Intercept RAM and find this game's active previews
        # 2. Check the RAM cache for any transient maneuvers active in this specific game
         # 2. Check the RAM cache for any transient maneuvers active in this specific game
        # 2. Check the RAM cache for any transient maneuvers active in this specific game
        prefix = f"{game_id}-"
        injected_preview_lines = []

        # Read file records once to pull baseline positioning metrics for current cars
        current_game_records = GameEngine.read_game_file(map_path)

        for key, ghost_node in ACTIVE_PREVIEWS.items():
            if key.startswith(prefix) and ghost_node:
                # Isolate the username from the cache key string
                username = key.rsplit('-', 1)[1] if '-' in key else ''

                # Create an isolated copy to safely update coordinate maps
                ghost_copy = ghost_node.copy()
                ghost_copy['ProposedCarPosition'] = 'ProposedCarPosition'
                ghost_copy['owner'] = username

                # Look up the user's permanent, locked-in car position line from disk
                orig_car = None
                for record in reversed(current_game_records):
                    if record.get('CarPosition') == 'CarPosition' and record.get('owner') == username:
                        orig_car = record
                        break

                if orig_car:
                    # ── 📐 THE LEGACY MANEUVER CORNER-SWING ALGORITHM ──
                    orig_x = float(orig_car.get('local_starting_x_qty', 0))
                    orig_y = float(orig_car.get('local_starting_y_qty', 0))
                    orig_heading = float(orig_car.get('orientation', 0))
                    ghost_heading = float(ghost_copy.get('orientation', 0))

                    # Core dimensions in pixels (matching 21x41 sprite grid assets)
                    half_w = 10.5
                    half_h = 20.5
                    car_len = 40.0

                    # Compute center location of base vehicle asset box in pixel units
                    orig_center_x = orig_x * 40.0 + half_w
                    orig_center_y = orig_y * 40.0 + half_h

                    # Directional unit vectors for original car
                    rad_o = math.radians(orig_heading)
                    fwd_x = math.sin(rad_o)
                    fwd_y = -math.cos(rad_o)
                    rgt_x = math.cos(rad_o)
                    rgt_y = math.sin(rad_o)

                    # STEP 1: Move center exactly one car length forward along orientation
                    step1_center_x = orig_center_x + car_len * fwd_x
                    step1_center_y = orig_center_y + car_len * fwd_y

                    # Determine if it's a left or right bend automatically from heading delta
                    heading_delta = (ghost_heading - orig_heading) % 360
                    is_right_bend = 0 < heading_delta < 180

                    # STEP 2: Identify the rear pivot corner of the step 1 position
                    # Right bend = back-right corner; Left bend = back-left corner
                    side_multiplier = 1.0 if is_right_bend else -1.0

                    pivot_x = step1_center_x - half_h * fwd_x + (half_w * side_multiplier) * rgt_x
                    pivot_y = step1_center_y - half_h * fwd_y + (half_w * side_multiplier) * rgt_y

                    # Directional unit vectors for ghost car
                    rad_g = math.radians(ghost_heading)
                    gfwd_x = math.sin(rad_g)
                    gfwd_y = -math.cos(rad_g)
                    grgt_x = math.cos(rad_g)
                    grgt_y = math.sin(rad_g)

                    # Back-calculate the ghost car center to match its pivot corner exactly
                    ghost_center_x = pivot_x + half_h * gfwd_x - (half_w * side_multiplier) * grgt_x
                    ghost_center_y = pivot_y + half_h * gfwd_y - (half_w * side_multiplier) * grgt_y

                    # Translate aligned center pixels back into standard map grid coordinates
                    ghost_copy['local_starting_x_qty'] = (ghost_center_x - half_w) / 40.0
                    ghost_copy['local_starting_y_qty'] = (ghost_center_y - half_h) / 40.0
                    # ───────────────────────────────────────────────────

                injected_preview_lines.append(str(ghost_copy) + '\n')


        # 3. Combine persistent disk data + transient RAM preview data
        combined_map_payload = base_file_content + "".join(injected_preview_lines)

        # 4. Stream the combined text string straight into your MapRenderer public entry point
        renderer = MapRenderer()
        image = renderer.render_from_string(combined_map_payload)

        # 5. Output the image to the browser
        buffer = BytesIO()
        image.save(buffer, format='PNG')
        buffer.seek(0)

        response = send_file(buffer, mimetype='image/png')
        # Crucial: Stop browser caching so updates appear the millisecond a player steers
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        return response

    except Exception as e:
        print(f'Error rendering live memory map stream: {e}')
        return jsonify({'error': 'Failed to compile map preview output stream'}), 500

@app.route('/game_file_timestamp/<game_id>/<filename>', methods=['GET'])
@login_required
def game_file_timestamp(game_id, filename):
    """
    Returns the last-modified timestamp for a specific phase file
    belonging to a game's dedicated directory. Used by client-side polling
    to detect when another player has updated the shared game state.
    """
    filename = os.path.basename(filename)
    game_dir = game_dir_path(game_id)
    map_path = os.path.join(game_dir_path(game_id), filename)

    # SAFETY: Check if the folder went missing due to an engine reset or cleanup
    if not os.path.isdir(game_dir):
        return jsonify({'error': 'Active game directory missing or deleted', 'clear_session': True}), 404

    if not os.path.exists(map_path):
        return jsonify({'error': 'Target file not found for timestamp checking'}), 404
    try:
        mtime = os.path.getmtime(map_path)
        return jsonify({'filename': filename, 'mtime': mtime}), 200
    except Exception as e:
        print(f'Error getting file timestamp structure: {e}')
        return jsonify({'error': 'Failed to get timestamp'}), 500

@app.route('/api/game/get_firing_dialog_data', methods=['POST'])
@login_required
def get_firing_dialog_data():
    """
    Builds the data needed to populate the Firing Action dialog:
    crew members (with used/available status), weapons/accessories
    (with used/available status), and a list of possible targets.
    To-hit calculation for each target is handled separately (later).
    """
    data = request.get_json() or {}
    game_id = str(data.get('game_id', '')).strip()
    username = session['username']

    if not game_id:
        return jsonify({'error': 'game_id is required'}), 400

    try:
        # 1. Locate this player's design snapshot file
        players = db.get_game_players(game_id)
        player_entry = next((p for p in players if p['username'] == username), None)
        if not player_entry:
            return jsonify({'error': 'You are not a player in this game'}), 404

        position_number = player_entry.get('position_number')
        design = player_entry.get('design')
        if not position_number or not design:
            return jsonify({'error': 'No design assigned for this player'}), 400

        snapshot_filename = f"player_{position_number}_{design}"
        snapshot_path = os.path.join(game_dir_path(game_id), snapshot_filename)

        if not os.path.exists(snapshot_path):
            return jsonify({'error': f'Car snapshot file not found: {snapshot_filename}'}), 404

        car_records = GameEngine.read_game_file(snapshot_path)
        if not car_records or not isinstance(car_records[0], dict):
            return jsonify({'error': 'Car snapshot file is empty or malformed'}), 500

        car_record = car_records[0]

        # ── NEW: READ CURRENT GAME FILE EARLY FOR DROPPED WEAPON VALIDATION ──
        game_dir = game_dir_path(game_id)
        # Using sorted with getmtime ensures we evaluate the current chronological phase file
        game_files = sorted(
            [f for f in os.listdir(game_dir) if re.match(r'^T\d+P', f) and f.endswith('.txt')],
            key=lambda f: os.path.getmtime(os.path.join(game_dir, f))
        )
        if not game_files:
            return jsonify({'error': 'No active game state file found'}), 404

        phase_filepath = os.path.join(game_dir, GameEngine.latest_phase_file(game_dir))
        phase_records = GameEngine.read_game_file(phase_filepath)

        # Scan phase records to see if this user has already dropped a weapon asset this phase
        has_dropped_weapon_this_phase = any(
            r.get('DroppedWeaponAsset') == 'DroppedWeaponAsset' and r.get('deployed_by') == username
            for r in phase_records
        )

        # 2. Crew members, with used/available status
        crew_roster = GameEngine.get_crew_roster(car_record)
        used_crew = car_record.get('firing_actions_used_this_turn', [])

        turn_now = int(re.match(r'^T(\d+)', os.path.basename(phase_filepath)).group(1)) if re.match(r'^T(\d+)', os.path.basename(phase_filepath)) else 0
        crew_list = []
        for member in crew_roster:
            # Default check against standard turn limits
            is_member_available = member["id"] not in used_crew
            reason = '' if is_member_available else 'already acted this turn'

            # ── DROPPED WEAPONS LOCKOUT ──
            # If the driver has deployed a mine this phase, force availability to False
            if member["title"] == "Driver" and has_dropped_weapon_this_phase:
                is_member_available = False
                reason = 'dropped a weapon this phase'

            fit, why_not = crew_fit_to_fire(car_record, member["id"], phase_records, username, turn_now)
            if not fit:
                is_member_available, reason = False, why_not
            state_member = vehicle.crew_state_member(car_record, member["id"])
            crew_list.append({
                "id": member["id"],
                "title": member["title"],
                "available": is_member_available,
                "reason": reason,
                "condition": vehicle.status_word(state_member) if state_member else 'ok',
            })

        # 3. Weapons/accessories, with used/available status
        used_weapons = car_record.get('weapons_used_this_turn', [])
        link_actions = GameEngine.get_link_actions(car_record)
        single_actions = GameEngine.get_available_firing_actions(car_record)

        start_vals = phase_start_values(phase_records, username)
        dead_weapons = {w['id'] for w in (car_record.get('damage_state') or {}).get('weapons') or []
                        if _at_phase_start(w, w['id'], start_vals).get('dp', 1) <= 0}
        engine_out = vehicle.power_plant_out(car_record)

        def member_state_ids(action):
            if action['type'] == 'link':
                return [m for m in action.get('members', []) if str(m).startswith('weapon-')]
            sid = state_weapon_id(action['id'])
            return [sid] if sid else []

        for action in link_actions + single_actions:          # shots left, for the dialog; 'reload' when the next action swaps a magazine
            shots = [weapon_ammo_status(car_record, a) for a in ([GameEngine._translate_row_id_to_position_id(m) for m in action.get('members', [])]
                                                                 if action['type'] == 'link' else [action['id']])]
            counted = [sh for sh in shots if sh[0] is not None]
            if counted:
                action['ammo'] = min(sh[0] for sh in counted)
                action['spare_mags'] = min(sh[1] for sh in counted)
                action['reload'] = action['ammo'] == 0 and action['spare_mags'] > 0
            sid_l = state_weapon_id(action['id']) if action['type'] != 'link' else None
            entry_l = vehicle.ammo_table(car_record).get(sid_l) if sid_l else None
            if entry_l and entry_l.get('loads'):               # mixed ammunition: the dialog lets the player pick the load
                action['loads'] = [{'name': l['name'], 'shots': l['shots']} for l in entry_l['loads']]
                action['loaded'] = vehicle.next_load(car_record, sid_l)

        def is_available(action):
            # 1. Direct Lockout: Check if this specific weapon's ID is in the used history
            if action['id'] in used_weapons:
                return False

            # 2. Destroyed (as of the start of this phase), a laser with no power plant, or out of ammunition with no spare magazine
            ids = member_state_ids(action)
            if any(i in dead_weapons for i in ids):
                action['reason'] = 'destroyed'
                return False
            if engine_out and any(vehicle.is_laser(w.get('name')) for w in (weapon_info(car_record, i) for i in ids) if w):
                action['reason'] = 'no power plant'
                return False
            if action.get('ammo') == 0 and not action.get('reload'):
                action['reason'] = 'out of ammunition'
                return False

            # 3. Link Action Verification Layer
            if action['type'] == 'link':
                # A weapon link bundle is unavailable if any of its individual constituent
                # weapons were already fired on their own (or inside a different link combination)
                return not any(m in used_weapons for m in action.get('members', []))

            # 4. Reverse Link Dependency check
            # An individual weapon system row becomes unavailable if it was already fired
            # collectively as part of an active linked weapons group action bundle
            for link in link_actions:
                if action['id'] in link.get('members', []) and link['id'] in used_weapons:
                    return False
            return True

        # automatic fire (rulebook p.43): a single weapon, not in a turret, can be put on automatic (or taken off) as a firing action
        for action in link_actions + single_actions:
            ids = member_state_ids(action)
            action['automatic'] = bool(ids) and any(on_automatic(car_record, i) for i in ids)
            if action['type'] != 'link' and ids:
                _, fac = GameEngine.get_weapon_facing_and_name(car_record, action['id'])
                action['auto_ok'] = str(fac).lower() not in ('top', 'turret')
            else:
                action['auto_ok'] = False

        # Links are listed first, per the design convention notes
        weapon_list = [
            {**action, "available": is_available(action)}
            for action in link_actions
        ] + [
            {**action, "available": is_available(action)}
            for action in single_actions
        ]

        # 4. Targets — every other player's current CarPosition in this game
        targets = [
            {
                "owner": r.get('owner'),
                "car_image_name": r.get('car_image_name'),
                "to_hit": None  # calculated separately, later
            }
            for r in phase_records
            if r.get('CarPosition') == 'CarPosition' and r.get('owner') != username
        ] + [                                                  # other players' crew on foot (pedestrians.py)
            {"owner": p['id'], "label": f"{p['owner']}'s {p['title']} (on foot{', prone' if p.get('prone') else ''})",
             "pedestrian": True, "car_image_name": None, "to_hit": None}
            for p in pedestrians.all_peds(phase_records)
            if p.get('owner') != username and p.get('condition') != 'dead'
        ]

        return jsonify({
            'crew': crew_list,
            'weapons': weapon_list,
            'targets': targets
        }), 200

    except Exception as e:
        print(f'Error building firing dialog data: {e}')
        return jsonify({'error': 'Failed to build firing dialog data'}), 500

def place_damage_counters(damage_reports: list, file_data: list, phase_file: str) -> None:
    """Debris and obstacles thrown by damage (10-19 points to a car this phase: debris; 20 or more: an obstacle - see debris.py),
    appended to file_data (the phase file's records). Each report that threw something gets 'counters': their ids.
    A counter goes where the car was when it was hit (the report's 'at_pose'), else where the car is now."""
    counter_ids = {c.get('id') for c in counters_in(file_data)}
    for rep in damage_reports:
        drops = rep.get('drops') or {}
        if not (drops.get('debris') or drops.get('obstacle')):
            continue
        car_now = rep.get('at_pose') or next((r for r in reversed(file_data) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == rep['owner']), None)
        if car_now is None:
            continue
        new_counters = counters_for_tally(drops, car_now, rep['side'], rep['owner'], phase_file, counter_ids,
                                          existing_counters=counters_in(file_data))
        file_data.extend(new_counters)
        rep['counters'] = [c['id'] for c in new_counters]
        for c in new_counters:
            print(f"[DEBRIS] {c['id']}: {c['kind']} from {rep['owner']} ({c.get('why', '')}) at "
                  f"({c['local_starting_x_qty']}, {c['local_starting_y_qty']}) {c['width_px']:g}x{c['length_px']:g} px, {rep['side']} side")


def state_weapon_id(action_id: str):
    """The firing dialog's 'weapon-<n>-<unit>' (n counted from 0) -> the damage state's 'weapon-<n+1>-<unit>'; None for anything else."""
    m = re.match(r'^weapon-(\d+)-(\d+)$', str(action_id or ''))
    return f"weapon-{int(m.group(1)) + 1}-{m.group(2)}" if m else None


def action_state_ids(car_record: dict, action_id: str) -> list:
    """The damage-state weapon ids ('weapon-<n>-<unit>', n from 1) a firing action uses: one weapon, or every weapon of a link."""
    if str(action_id or '').startswith('link-'):
        link = next((l for l in GameEngine.get_link_actions(car_record) if l['id'] == action_id), None)
        return [m for m in (link or {}).get('members', []) if str(m).startswith('weapon-')]       # link members already count from 1
    sid = state_weapon_id(action_id)
    return [sid] if sid else []


def sustained_bonus(car_record: dict, state_ids: list, target_key: str, turn: int) -> int:
    """Sustained fire (rulebook p.39): the second shot in as many turns at the same target with the same weapon +1, the third and later +2.
    car_record['sustained'] = {state weapon id: {'target', 'turn', 'count'}}: the last turn each weapon fired, at what, and how many turns
    in a row. A link counts only if every weapon in it qualifies (the smallest count)."""
    table = car_record.get('sustained') or {}
    counts = []
    for sid in state_ids:
        e = table.get(sid) or {}
        counts.append(int(e.get('count', 0)) if e.get('target') == target_key and int(e.get('turn', -9)) == turn - 1 else 0)
    n = min(counts) if counts else 0
    return 0 if n <= 0 else 1 if n == 1 else 2


def note_sustained(car_record: dict, state_ids: list, target_key, turn: int) -> None:
    """Records a shot for sustained fire (target_key None: a shot that breaks it - automatic fire, or no target)."""
    table = car_record.setdefault('sustained', {})
    for sid in state_ids:
        e = table.get(sid) or {}
        if target_key is None:
            table.pop(sid, None)
            continue
        same = e.get('target') == target_key and int(e.get('turn', -9)) == turn - 1
        table[sid] = {'target': target_key, 'turn': turn, 'count': (int(e.get('count', 0)) + 1) if same else 1}


def on_automatic(car_record: dict, state_id: str) -> bool:
    return state_id in (car_record.get('automatic') or [])


def phase_start_values(file_data: list, owner: str) -> dict:
    """Damage is resolved simultaneously at the end of the phase (rulebook p.38): what a car's crew and weapons had when this combat
    phase began, as {damage report 'what' (e.g. 'Driver (crew-1)', 'front Machine Gun (weapon-1-1)'): dp}, for every item hit so far
    in this phase file. Items not listed have not been hit this phase."""
    out = {}
    for r in file_data or []:
        for rep in (r.get('damage') or []) if isinstance(r.get('damage'), list) else []:
            if not isinstance(rep, dict) or rep.get('owner') != owner:
                continue
            for ch in rep.get('changes') or []:
                out.setdefault(str(ch.get('what')), ch.get('before'))
    return out


def _at_phase_start(item: dict, label_suffix: str, start_values: dict) -> dict:
    """A copy of a damage-state item (crew member or weapon) with the dp it had when the phase began."""
    for what, before in start_values.items():
        if what.endswith(f"({label_suffix})"):
            return dict(item, dp=before)
    return item


def crew_fit_to_fire(car_record: dict, crew_id: str, file_data: list, owner: str, turn: int):
    """(True, '') or (False, why) for a crew member taking a firing action: dead or unconscious crew cannot (as they were when this
    phase began), and a substitute driver cannot fire in a turn he has steered."""
    member = vehicle.crew_state_member(car_record, crew_id)
    if member is None:
        return True, ''
    member = _at_phase_start(member, member['id'], phase_start_values(file_data, owner))
    cond = vehicle.status_word(member)
    if not vehicle.can_act(member):
        return False, f"{member.get('title', 'That crew member')} is {cond}"
    if car_record.get('substitute_driver') == member['id'] and int(car_record.get('sub_steered_turn') or -1) == turn:
        return False, f"{member.get('title')} is driving and has steered this turn"
    return True, ''


def weapon_ammo_status(car_record: dict, action_id: str):
    """(shots left or None for unlimited, spare magazines) for a dialog weapon id."""
    sid = state_weapon_id(action_id)
    entry = vehicle.ammo_table(car_record).get(sid) if sid else None
    if entry is None:
        return None, 0
    return int(entry['shots']), int(entry.get('mags', 0))


def firing_weapons(car_record: dict, weapon_id: str, file_data: list = None, owner: str = '', automatic: bool = False):
    """The weapons a firing action fires, as gunfire.weapon_info dicts: one for 'weapon-<n>-<unit>' (n counted from 0, as the
    firing dialog sends it), every weapon member of 'link-<n>'. Returns (weapons, error); accessories are never in the list.
    A weapon the car's damage state shows as destroyed cannot fire."""
    wid = str(weapon_id or '')
    if wid.startswith('link-'):
        link = next((l for l in GameEngine.get_link_actions(car_record) if l['id'] == wid), None)
        ids = [m for m in (link or {}).get('members', []) if str(m).startswith('weapon-')]     # links already count groups from 1
    else:
        m = re.match(r'^weapon-(\d+)-(\d+)$', wid)
        ids = [f"weapon-{int(m.group(1)) + 1}-{m.group(2)}"] if m else []
    weapons = [w for w in (weapon_info(car_record, i) for i in ids) if w]
    state = car_record.get('damage_state') or {}
    start = phase_start_values(file_data, owner) if file_data is not None else {}
    dead = {w['id'] for w in state.get('weapons') or [] if _at_phase_start(w, w['id'], start).get('dp', 1) <= 0}
    destroyed = [w for w in weapons if w['id'] in dead]
    if destroyed:
        return [], f"{destroyed[0]['name']} has been destroyed and cannot fire."
    if vehicle.power_plant_out(car_record):
        lasers = [w for w in weapons if vehicle.is_laser(w['name'])]
        if lasers:
            return [], f"{lasers[0]['name']} cannot fire: the power plant is destroyed."
    empty = [w for w in weapons if vehicle.ammo_left(car_record, w['id']) == 0]
    if empty:
        return [], f"{empty[0]['name']} is out of ammunition."
    auto = [w for w in weapons if on_automatic(car_record, w['id'])]
    if auto and not automatic:
        return [], f"{auto[0]['name']} is on automatic: take it off automatic first."
    return weapons, None


AUTO_FIRE_REACH = 40.0        # inches: how far the line of an automatic weapon is followed (the range modifiers end it sooner)


def automatic_line_targets(records: list, owner: str, facing: str) -> list:
    """The cars across the line straight out from the middle of `facing` of owner's car (rulebook p.43), nearest first."""
    from collision import quad_hits_polyline
    me = next((r for r in reversed(records) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == owner), None)
    if not me:
        return []
    fl, fr, br, bl = car_footprint(float(me['local_starting_x_qty']), float(me['local_starting_y_qty']), float(me['orientation']))
    a = math.radians(float(me['orientation']))
    fwd, right = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
    start, d = {'front': (((fl[0] + fr[0]) / 2, (fl[1] + fr[1]) / 2), fwd),
                'back': (((bl[0] + br[0]) / 2, (bl[1] + br[1]) / 2), (-fwd[0], -fwd[1])),
                'left': (((fl[0] + bl[0]) / 2, (fl[1] + bl[1]) / 2), (-right[0], -right[1])),
                'right': (((fr[0] + br[0]) / 2, (fr[1] + br[1]) / 2), right)}.get(str(facing).lower(), (None, None))
    if start is None:
        return []
    reach = AUTO_FIRE_REACH * MAP_GRID
    line = [start, (start[0] + d[0] * reach, start[1] + d[1] * reach)]
    seen, hits = set(), []
    for r in reversed(records):
        o = r.get('owner')
        if r.get('CarPosition') != 'CarPosition' or o == owner or o in seen:
            continue
        seen.add(o)
        quad = car_footprint(float(r['local_starting_x_qty']), float(r['local_starting_y_qty']), float(r['orientation']))
        if quad_hits_polyline(quad, line):
            cx, cy = sum(p[0] for p in quad) / 4, sum(p[1] for p in quad) / 4
            hits.append((math.hypot(cx - start[0], cy - start[1]), o))
    return [o for _, o in sorted(hits)]


def automatic_fire(game_dir: str, records: list, turn: int) -> None:
    """End of the turn's movement (rulebook p.43): every weapon on automatic fires once along its line - at the nearest car across it,
    with the standard modifiers but no aiming (compute_to_hit automatic=True) - and uses a shot whether or not anything is there.
    Dropped weapons on automatic drop at the start of each phase's combat instead (auto_drop_combat). The FireRecords go into `records`."""
    game_id = os.path.basename(os.path.normpath(game_dir))
    paths = player_snapshot_paths(game_id)
    phase_file = f"T{turn}P5A.txt"
    for owner, path in paths.items():
        if not path or not os.path.exists(path):
            continue
        rec, wrapped = read_snapshot(path)
        auto = list((rec or {}).get('automatic') or [])
        if not auto or rec.get('wrecked'):
            continue
        for sid in auto:
            w = weapon_info(rec, sid)
            if not w or dropped.classify(w['name'])[0]:
                continue
            rec, wrapped = read_snapshot(path)                     # re-read: a shot before this one may have changed it
            weapons, err = firing_weapons(rec, f"weapon-{int(sid.split('-')[1]) - 1}-{sid.split('-')[2]}", None, owner, automatic=True)
            if err:
                print(f"[AUTO FIRE] {owner} {w['name']}: {err}")
                continue
            vehicle.use_shot(rec, sid)
            write_snapshot(path, rec, wrapped)
            dialog_id = f"weapon-{int(sid.split('-')[1]) - 1}-{sid.split('-')[2]}"
            for target in automatic_line_targets(records, owner, w['facing']):
                th = compute_to_hit(game_id, owner, dialog_id, target, None, 'body', automatic=True)
                if th.get('possible'):
                    roll_firing_action(game_id, owner, target, '', dialog_id, weapons, th, records, phase_file, automatic=True)
                    break
            else:
                print(f"[AUTO FIRE] {owner}'s {w['name']} fires on automatic: nothing across its line")


import end_of_turn as _end_of_turn_module
_end_of_turn_module.AUTO_FIRE_HOOK = automatic_fire


def roll_firing_action(game_id: str, shooter: str, target: str, crew_id: str, weapon_id: str, weapons: list, to_hit: dict,
                       file_data: list, phase_file: str, target_part: str = 'body', automatic: bool = False) -> dict:
    """Rolls one firing action and records it in file_data (the combat phase file's records):
    a 2d6 to-hit roll for EACH weapon fired (linked weapons each roll separately - rulebook p.48; a 2 always misses), then, for each
    weapon that hits, its damage dice onto the side of the target that faces it (gunfire.py), applied to the target's damage state
    with debris and obstacles. Every roll is a dice event in the FireRecord, so every player's page animates it.
    Returns the FireRecord."""
    rng = damage_module_rng()
    prefix = f"{os.path.splitext(phase_file)[0]}-"                       # 'T1P1C-G1': unique through the whole game
    first = 1 + sum(len(r.get('dice') or []) for r in file_data if r.get('FireRecord'))
    needed = int(to_hit['needed_roll'])
    attacker, defender = to_hit['_attacker'], to_hit['_defender']
    events, orders, shots = [], [], []
    for w in weapons:
        dice = [rng.randint(1, 6), rng.randint(1, 6)]
        total = sum(dice)
        hit = total != 2 and total >= needed
        unit = w['id'].rsplit('-', 1)[-1]
        name = f"{w['name']} #{unit}" if len(weapons) > 1 else w['name']
        events.append({'id': f"{prefix}G{first + len(events)}", 'kind': 'to-hit', 'between': [shooter, target],
                       'expression': '2d6', 'count': 2, 'modifier': 0, 'rolls': dice, 'total': total, 'damage': 0,
                       'needed': needed, 'hit': hit,
                       'caption': f"{shooter}'s {name} at {target}: needs {needed}+, rolled {total} - "
                                  + ('HIT' if hit else 'MISS' + (' (a 2 always misses)' if total == 2 else ''))})
        shot = {'weapon_id': w['id'], 'weapon': w['name'], 'to_hit_roll': events[-1]['id'], 'rolled': total, 'hit': hit}
        if hit:
            res = resolve_gunfire_shot(shooter, target, [w], attacker, defender, hit=True, rng=rng,
                                       first_id=first + len(events), id_prefix=prefix, crew_id=crew_id, target_part=target_part)
            events.extend(res['rolls'])
            orders.extend(res['orders'])
            shot.update(res['record']['shots'][0])
        shots.append(shot)
    reports = []
    if pedestrians.is_ped_id(target):                                     # a pedestrian: his name in the captions, his DP take the hits
        ped = pedestrians.find(file_data, target)
        label = f"{ped['owner']}'s {ped['title']} (on foot)" if ped else target
        for ev in events:
            ev['caption'] = re.sub(re.escape(label) + r"'s (front|back|left|right|top|underbody)\b", label, ev['caption'].replace(target, label))
            ev['between'] = [shooter] + ([ped['owner']] if ped else [])
        if orders and ped:
            reports = apply_pedestrian_hits(game_id, ped, orders, file_data, phase_file, shooter)
        orders = []
    for ev in events:
        print(f"[DICE] {ev['id']}: {ev['caption']}")

    if orders:
        pose = {k: defender.get(k) for k in ('local_starting_x_qty', 'local_starting_y_qty', 'orientation')}
        for o in orders:
            o['at_pose'] = pose                                            # debris lands where the target is
        reports = apply_damage_orders(player_snapshot_paths(game_id), orders, phase_file=phase_file, file_data=file_data)
        for rep in reports:
            print(f"[DAMAGE] {rep['owner']} {rep['side']}: {rep['points']} pts ({rep['why']})"
                  + (f" - {rep['skipped']}" if rep.get('skipped') else f" -> internal={rep['went_internal']}, through={rep.get('passed_through', 0)} to {rep.get('exit_side')}, lost={rep['lost']}, destroyed={rep['destroyed']}"))
        # hit-location dice (cycles, a trike's nose, ...) for the page, then any tire the shots destroyed
        for rep in reports:
            for lr in rep.get('location_rolls') or []:
                events.append({'id': f"{prefix}G{first + len(events)}", 'kind': 'hit-location', 'between': [shooter, target],
                               'expression': f"{len(lr['rolls'])}d6", 'count': len(lr['rolls']), 'modifier': 0, 'rolls': lr['rolls'], 'total': sum(lr['rolls']),
                               'damage': 0, 'caption': f"{target}: {lr['caption']}"})
                print(f"[DICE] {events[-1]['id']}: {events[-1]['caption']}")
        blown = [d.split(' ', 1)[1] for rep in reports for d in rep.get('destroyed') or [] if d.startswith('tire ')]
        if blown:
            try:
                handling_rules.blowout_event(player_snapshot_paths(game_id).get(target), target, blown,
                                             int(float(defender.get('current_speed', 0) or 0)), file_data, phase_file,
                                             why=f"tire shot out by {shooter}")
            except Exception as bl_err:
                traceback.print_exc()
                print(f"[HANDLING ERROR] blowout: {bl_err}")
        place_damage_counters(reports, file_data, phase_file)
        driver_hit_hazards(reports, player_snapshot_paths(game_id), {target: int(float(defender.get('current_speed', 0) or 0))},
                           file_data, phase_file)
        # enemy fire is a hazard for the target: 1-5 hits D1, 6-9 D2, 10+ D3 (a linked volley is totalled first)
        hits = sum(o['points'] for o in orders)
        try:
            handling_event(player_snapshot_paths(game_id).get(target), target, hazard_for_gunfire(hits), 'hazard',
                           int(float(defender.get('current_speed', 0) or 0)), f"hit by {shooter}'s fire ({hits} points)",
                           file_data, phase_file)
        except Exception as hc_err:
            traceback.print_exc()
            print(f"[HANDLING ERROR] gunfire: {hc_err}")

    m = re.match(r'^T(\d+)P(\d+)', phase_file)
    record = {'FireRecord': 'FireRecord', 'round': int(m.group(1)) if m else 1, 'phase': int(m.group(2)) if m else 1,
              'shooter': shooter, 'target': target, 'crew_id': crew_id, 'weapon_id': weapon_id,
              'weapon_ids': [w['id'] for w in weapons], 'hit': any(sh['hit'] for sh in shots),
              'to_hit': {k: to_hit.get(k) for k in ('needed_roll', 'base_to_hit', 'modifiers', 'breakdown', 'distance_inches', 'arc_facing')},
              'target_part': target_part, 'automatic': automatic,
              'shots': shots, 'dice': events, 'damage': reports, 'resolved': True}
    file_data.append(record)
    return record


def apply_pedestrian_hits(game_id: str, ped: dict, orders: list, file_data: list, phase_file: str, shooter: str) -> list:
    """Gunfire damage orders on a pedestrian (pedestrians.damage: armor, then his DP; at least 1 point a hit). His health is his crew
    entry in his vehicle's snapshot; the Pedestrian record in file_data shows his condition. Returns damage reports."""
    path = player_snapshot_paths(game_id).get(ped['owner'])
    rec, wrapped = read_snapshot(path) if path and os.path.exists(path) else (None, None)
    member = pedestrians.crew_member(rec, ped['crew_id']) if rec else None
    if member is None:
        return []
    reports, side_events = [], []
    for o in orders:
        before = member.get('dp')
        armor, taken = pedestrians.damage(member, o['points'], o.get('source', 'gunfire'))
        pedestrians.refresh(ped, member)
        reports.append({'owner': ped['owner'], 'pedestrian': ped['id'], 'side': 'pedestrian', 'points': o['points'], 'why': o.get('why'),
                        'armor': armor, 'taken': taken, 'dp_before': before, 'dp_after': member.get('dp'), 'condition': ped['condition'],
                        'went_internal': False, 'lost': [], 'destroyed': [ped['id']] if ped['condition'] == 'dead' else []})
        side_events.append({'kind': 'pedestrian', 'rolls': [], 'between': [shooter, ped['owner']],
                            'caption': pedestrians.describe_damage(f"{ped['owner']}'s {ped['title']}", armor, taken, member)})
    write_snapshot(path, rec, wrapped)
    record_side_events(file_data, phase_file, side_events, 'pedestrian hit', ped['owner'])
    return reports


def run_over_pedestrians(game_id: str, driver: str, file_data: list, phase_file: str, start_pose: tuple, path_quads: list,
                         speed, reverse: bool = False) -> None:
    """A car's move crossed pedestrians' squares (rulebook p.60): the collision dice at the car's speed, all of it to the pedestrian
    (impact armor protects), 1/5 of it (his DM) to the car's front (its back in reverse); hitting a pedestrian is a D3 hazard."""
    import damage as _dmg
    from collision import footprint_from_center
    sx, sy, sh = start_pose
    start_quad = footprint_from_center(float(sx) * MAP_GRID + CAR_HALF_W, float(sy) * MAP_GRID + CAR_HALF_H, float(sh))
    key = os.path.splitext(phase_file)[0][:-1] if phase_file[-5:-4] in ('M', 'C') else os.path.splitext(phase_file)[0]
    victims = pedestrians.run_over(file_data, driver, path_quads, start_quad, key)
    speed = abs(int(float(speed or 0)))
    if not victims or speed <= 0:
        return
    paths = player_snapshot_paths(game_id)
    for ped in victims:
        roll = _dmg.ram_roll(speed, damage_module_rng())
        to_car = int(roll['damage'] * pedestrians.PED_DM)
        events = []
        path = paths.get(ped['owner'])
        rec, wrapped = read_snapshot(path) if path and os.path.exists(path) else (None, None)
        member = pedestrians.crew_member(rec, ped['crew_id']) if rec else None
        text = ''
        if member is not None:
            armor, taken = pedestrians.damage(member, roll['damage'], 'collision', min_one=False)
            pedestrians.refresh(ped, member)
            write_snapshot(path, rec, wrapped)
            text = pedestrians.describe_damage(ped['title'], armor, taken, member)
        events.append({'kind': 'run-over', 'rolls': roll['rolls'], 'between': [driver, ped['owner']], 'damage': roll['damage'],
                       'caption': f"{driver} runs down {ped['owner']}'s {ped['title']} at {speed} mph: {roll['expression']} = {roll['damage']}"
                                  f"; {text}; the car takes {to_car} (DM 1/5)"})
        record_side_events(file_data, phase_file, events, 'pedestrian run over', driver)
        if to_car > 0:
            apply_damage_orders(paths, [{'owner': driver, 'side': 'back' if reverse else 'front', 'points': to_car, 'source': 'collision',
                                         'why': f"ran down {ped['owner']}'s {ped['title']}"}], phase_file=phase_file, file_data=file_data)
        handling_event(paths.get(driver), driver, pedestrians.RUN_OVER_HAZARD, 'hazard', speed, 'hit a pedestrian', file_data, phase_file)


def damage_module_rng():
    """The dice for gunfire: damage.RNG when a test has fixed it, otherwise the system's random source."""
    import damage as _dmg
    return _dmg.RNG or random.SystemRandom()


@app.route('/api/game/confirm_firing_action', methods=['POST'])
@login_required
def confirm_firing_action():
    data = request.get_json() or {}
    game_id = str(data.get('game_id', '')).strip()
    crew_id = str(data.get('crew_id', '')).strip()
    weapon_id = str(data.get('weapon_id', '')).strip()
    target_owner = str(data.get('target_owner', '') or '').strip()
    target_part = str(data.get('target_part', '') or 'body').strip()
    auto_toggle = str(data.get('automatic', '') or '').strip().lower()      # 'on' / 'off': put the weapon on or take it off automatic
    username = session['username']
    game_dir = game_dir_path(game_id)
    shot_weapons, shot_to_hit = [], None        # set when a weapon is fired at a target: the shot is rolled below

    if not game_id or not crew_id or not weapon_id:
        return jsonify({'error': 'game_id, crew_id, and weapon_id are required'}), 400

    try:
        # ── 1. PASS ACTION INTERCEPT ──
        if weapon_id == "none" and crew_id == "none":
            print(f"[COMBAT PASS] Player {username} elected to take no action.")
            pass_intercept = True
        else:
            pass_intercept = False

        crew_title = None
        fired_names = []

        if not pass_intercept:
            # ── STANDARD ACTIVE WEAPON SYSTEM PROCESSING ──
            players = db.get_game_players(game_id)
            player_entry = next((p for p in players if p['username'] == username), None)
            if not player_entry:
                return jsonify({'error': 'You are not a player in this game'}), 404

            position_number = player_entry.get('position_number')
            design = player_entry.get('design')
            if not position_number or not design:
                return jsonify({'error': 'No design assigned for this player'}), 400

            snapshot_filename = f"player_{position_number}_{design}"
            snapshot_path = os.path.join(game_dir, snapshot_filename)

            if not os.path.exists(snapshot_path):
                return jsonify({'error': f'Car snapshot file not found: {snapshot_filename}'}), 404

            car_records = GameEngine.read_game_file(snapshot_path)
            if not car_records or not isinstance(car_records[0], dict):
                return jsonify({'error': 'Car snapshot file is empty or malformed'}), 500

            car_record = car_records[0]

            # Validate the crew member exists and hasn't already fired this turn
            crew_roster = GameEngine.get_crew_roster(car_record)
            valid_crew_ids = {member["id"] for member in crew_roster}

            if crew_id not in valid_crew_ids:
                return jsonify({'error': f'"{crew_id}" is not a valid crew member for this vehicle'}), 400

            used_crew = car_record.get('firing_actions_used_this_turn', [])
            if crew_id in used_crew:
                return jsonify({'error': 'That crew member has already taken a firing action this turn'}), 400

            # the phase as it stands (damage this phase takes effect at its end), and whether this crew member can act at all
            phase_now = GameEngine.latest_phase_file(game_dir)
            phase_records = read_game_file(os.path.join(game_dir, phase_now)) if phase_now else []
            turn_now = int(re.match(r'^T(\d+)', phase_now).group(1)) if re.match(r'^T(\d+)', phase_now or '') else 0
            fit, why_not = crew_fit_to_fire(car_record, crew_id, phase_records, username, turn_now)
            if not fit:
                return jsonify({'error': f'{why_not}: no firing action.'}), 400

            # Validate the weapon/accessory/link exists and hasn't already been used this turn
            link_actions = GameEngine.get_link_actions(car_record)
            single_actions = GameEngine.get_available_firing_actions(car_record)
            all_actions = link_actions + single_actions
            valid_ids = {action['id'] for action in all_actions}

            if weapon_id not in valid_ids:
                return jsonify({'error': f'"{weapon_id}" is not a valid weapon/accessory/link action for this vehicle'}), 400

            used_weapons = car_record.get('weapons_used_this_turn', [])

            selected_link = next((a for a in link_actions if a['id'] == weapon_id), None)
            if selected_link:
                ids_to_mark = [selected_link['id']] + selected_link['members']
            else:
                ids_to_mark = [weapon_id]

            if any(mid in used_weapons for mid in ids_to_mark):
                return jsonify({'error': 'That weapon, accessory, or link has already been used this turn'}), 400

            # An empty weapon with a spare magazine: this firing action swaps the magazine in (nothing is fired)
            reloaded = []
            action_state_ids = ([m for m in selected_link['members'] if str(m).startswith('weapon-')] if selected_link
                                else [state_weapon_id(weapon_id)])            # link members already count groups from 1
            toggled = None
            if auto_toggle in ('on', 'off'):
                # Putting a weapon on automatic, or taking it off, is a firing action and fires nothing (rulebook p.43)
                if selected_link or not action_state_ids[0]:
                    return jsonify({'error': 'Only a single weapon can be put on automatic.'}), 400
                sid = action_state_ids[0]
                w_name_t, w_facing_t = GameEngine.get_weapon_facing_and_name(car_record, weapon_id)
                if str(w_facing_t).lower() in ('top', 'turret'):
                    return jsonify({'error': 'A turret weapon cannot be put on automatic.'}), 400
                auto = list(car_record.get('automatic') or [])
                if auto_toggle == 'on' and sid not in auto:
                    auto.append(sid)
                elif auto_toggle == 'off' and sid in auto:
                    auto.remove(sid)
                car_record['automatic'] = auto
                note_sustained(car_record, [sid], None, turn_now)            # automatic fire breaks sustained fire
                toggled = auto_toggle
                target_owner = ''
            for wid in ([] if toggled else action_state_ids):
                if wid and vehicle.ammo_left(car_record, wid) == 0 and vehicle.reload(car_record, wid):
                    reloaded.append(wid)
            if reloaded:
                target_owner = ''

            # A weapon (or link) fired at a target is rolled: check now, before anything is spent, that it can be
            if target_owner and not weapon_id.startswith('accessory-'):
                if target_owner == username:
                    return jsonify({'error': 'You cannot fire at your own car'}), 400
                shot_weapons, shot_error = firing_weapons(car_record, weapon_id, phase_records, username)
                if shot_error:
                    return jsonify({'error': shot_error}), 400
                if shot_weapons:
                    shot_to_hit = compute_to_hit(game_id, username, weapon_id, target_owner, crew_id, target_part)
                    if not shot_to_hit.get('possible'):
                        return jsonify({'error': shot_to_hit.get('reason') or 'That shot is not possible'}), 400
                    for w in shot_weapons:
                        vehicle.use_shot(car_record, w['id'])
                    note_sustained(car_record, [w['id'] for w in shot_weapons], f"{target_owner}|{target_part}", turn_now)
                    shooter_member = vehicle.crew_state_member(car_record, crew_id)
                    if shooter_member and car_record.get('substitute_driver') == shooter_member['id']:
                        car_record['sub_fired_turn'] = turn_now          # he may not steer this turn (crash_motion.movement_restriction)
            elif not weapon_id.startswith('accessory-') and not reloaded and not toggled:
                for sid in action_state_ids:                          # fired with no target (dropped weapons, a burst at the ground)
                    if sid:
                        if vehicle.ammo_left(car_record, sid) == 0:
                            return jsonify({'error': 'That weapon is out of ammunition.'}), 400
                        vehicle.use_shot(car_record, sid)

            # Record the action(s) as spent and write the snapshot back
            used_crew.append(crew_id)
            used_weapons.extend(ids_to_mark)
            car_record['firing_actions_used_this_turn'] = used_crew
            car_record['weapons_used_this_turn'] = used_weapons

            car_records[0] = car_record
            GameEngine.write_game_file(snapshot_path, car_records)

            crew_title = next(m["title"] for m in crew_roster if m["id"] == crew_id)
            members = selected_link['members'] if selected_link else [weapon_id]
            if selected_link:
                members = [GameEngine._translate_row_id_to_position_id(m) for m in members]
            fired_names = []
            for aid in members:
                if aid.startswith('accessory-'):
                    nm = car_record.get(f"self.selected_accessory_{aid.split('-')[1]}", '')
                else:
                    nm, _ = GameEngine.get_weapon_facing_and_name(car_record, aid)
                if nm:
                    fired_names.append(nm)

        # ── 2. UPDATE THE COMBAT QUEUE, THEN CHECK FOR PHASE COMPLETION ──
        game_dir = game_dir_path(game_id)
        latest_name = GameEngine.latest_phase_file(game_dir)
        if not latest_name.endswith('C.txt'):
            return jsonify({'error': 'The game is not in a combat phase'}), 400
        latest_filepath = os.path.join(game_dir, latest_name)
        file_data = read_game_file(latest_filepath)

        combat_queue = next((e for e in reversed(file_data)
                             if e.get('CombatQueue') == 'CombatQueue'), None)
        if combat_queue is None:
            return jsonify({'error': 'No combat queue found in the current phase file'}), 404

        for p in combat_queue.get('players', []):
            if p['username'] == username:
                cw = p.setdefault('crew_weapons_list', {})
                if pass_intercept:
                    p['passed'] = True
                else:
                    cw[crew_title] = True
                    for nm in fired_names:
                        cw[nm] = True
                break

        fire_record = None
        if shot_weapons and shot_to_hit:
            fire_record = roll_firing_action(game_id, username, target_owner, crew_id, weapon_id, shot_weapons, shot_to_hit,
                                             file_data, latest_name, target_part=target_part)

        write_game_file(latest_filepath, file_data)
        shot_result = None
        if fire_record:
            shot_result = {'hit': fire_record['hit'], 'shots': fire_record['shots'],
                           'dice': [ev['id'] for ev in fire_record['dice']]}

        if combat_phase_complete(game_id, combat_queue):
            _, log_msg = PhaseProgressionManager.advance_to_next_phase_or_turn(game_id)
            return jsonify({'message': f'Combat complete. {log_msg}',
                            'phase_complete': True, 'shot': shot_result, 'reloaded': locals().get('reloaded') or [], 'automatic': locals().get('toggled'),
                            'crew_id': crew_id, 'weapon_id': weapon_id}), 200

        return jsonify({'message': f'Action registered for {username}. Waiting for remaining players...',
                        'phase_complete': False, 'shot': shot_result, 'reloaded': locals().get('reloaded') or [], 'automatic': locals().get('toggled'),
                        'crew_id': crew_id, 'weapon_id': weapon_id}), 200

    except Exception as e:
        traceback.print_exc()
        print(f'Error confirming firing action: {e}')
        return jsonify({'error': 'Failed to confirm firing action updates.'}), 500

@app.route('/api/game/confirm_turn_speed', methods=['POST'])
@login_required
def confirm_turn_speed():
    data = request.get_json() or {}
    game_id = str(data.get('game_id', '')).strip()
    username = session['username']
    raw_change = str(data.get('speed_change', 0)).strip().upper()
    want_reverse = None                                   # 'R<n>': start moving in reverse at n mph (from a standstill)
    if raw_change.startswith('R'):
        want_reverse, raw_change = True, raw_change[1:]
    try:
        speed_change = int(raw_change)
    except (TypeError, ValueError):
        return jsonify({'error': 'speed_change must be a number'}), 400

    if not game_id:
        return jsonify({'error': 'game_id is required'}), 400

    try:
        player_entry = next((p for p in db.get_game_players(game_id)
                             if p['username'] == username), None)
        if not player_entry:
            return jsonify({'error': 'You are not a player in this game'}), 404
        position_number = player_entry.get('position_number')
        design = player_entry.get('design')

        game_dir = game_dir_path(game_id)
        latest = GameEngine.latest_phase_file(game_dir)
        if not latest:
            return jsonify({'error': 'No active turn documentation found.'}), 404
        active_filepath = os.path.join(game_dir, latest)
        file_data = read_game_file(active_filepath)

        queue = next((e for e in reversed(file_data)
                      if e.get('MovementQueue') == 'MovementQueue'), None)
        if queue is None:
            return jsonify({'error': 'No movement queue found'}), 404

        # Once per turn: only players the server is still waiting on may choose
        pending = queue.get('speed_pending', [])
        if username not in pending:
            return jsonify({'error': 'You have already chosen your speed for this turn'}), 400

        # High-torque motors engaged or not for this turn (the dialog's checkbox)
        if data.get('htm') is not None:
            spath_h = player_snapshot_paths(game_id).get(username)
            srec_h, wrec_h = read_snapshot(spath_h)
            if srec_h is not None and vehicle.has_htm(srec_h):
                srec_h['htm'] = bool(data.get('htm'))
                write_snapshot(spath_h, srec_h, wrec_h)

        # Validate against the car's real limits
        lim = get_car_speed_limits(game_id, username)
        if lim is None:
            return jsonify({'error': 'Car not found'}), 404
        cur, top, accel = lim
        # Forward and reverse (rulebook p.11): changing direction needs a turn at a standstill first - the car must be at 0 now
        rv = reverse_options(game_id, username, cur)
        spath_rv = player_snapshot_paths(game_id).get(username)
        if want_reverse is None:
            want_reverse = rv['reverse'] and not (cur == 0 and speed_change > 0)
        if want_reverse != rv['reverse']:
            if cur != 0:
                return jsonify({'error': 'Stop for a turn before changing between forward and reverse.'}), 400
            if want_reverse and not rv['can_reverse']:
                return jsonify({'error': 'This vehicle cannot move in reverse.'}), 400
            srv, wrv = read_snapshot(spath_rv)
            srv['reverse'] = bool(want_reverse)
            write_snapshot(spath_rv, srv, wrv)
            cur, top, accel = get_car_speed_limits(game_id, username)
        forced = forced_speed_for(game_id, username, cur)
        if forced:                                       # spinning, rolling, no tires on two corners, wrecked: no choice
            speed_change = forced[0]
        new_speed = cur + speed_change
        if not forced and (speed_change % 5 != 0 or speed_change < -45 or speed_change > accel
                           or new_speed < 0 or new_speed > top):
            return jsonify({'error': 'That speed change is not allowed for this car'}), 400
        coast = None if forced else engine_coast_for(game_id, username, cur)
        if coast and speed_change > coast[0]:
            return jsonify({'error': f"The engine is dead: the car must slow at least {-coast[0]} mph this turn."}), 400

        car_node = next((r for r in reversed(file_data)
                         if r.get('CarPosition') == 'CarPosition' and r.get('owner') == username), None)
        if not car_node:
            return jsonify({'error': 'Car coordinate asset not found in turn database file'}), 404
        car_node['current_speed'] = new_speed

        # Hard-braking tire damage (Car Wars p. 41), applied to this player's snapshot
        damage_msg = f" Forced: {forced[1]}." if forced else ""
        if forced:                                       # a spinout or roll ends when the car halts
            spath = player_snapshot_paths(game_id).get(username)
            srec, swrapped = read_snapshot(spath) if spath and os.path.exists(spath) else (None, False)
            if srec is not None:
                note = crash_motion.stop_if_halted(srec, new_speed)
                if note:
                    write_snapshot(spath, srec, swrapped)
                    damage_msg += f" {note}."
        # Braking more than 10 mph is a maneuver (D1 at -15 ... D11 at -45, tire damage from -35): the handling check against the
        # Control Table at the speed it brakes from, with the control roll animated when one is needed (handling.braking_event).
        # A crash result it causes is due on the car's first move this turn (phase 0 of the turn).
        if speed_change < -10 and not forced:
            try:
                tn = re.match(r'^T(\d+)', latest)
                braking_event(player_snapshot_paths(game_id).get(username), username, -speed_change, cur, file_data,
                              f"T{tn.group(1) if tn else 1}P0M.txt")
                new_speed = int(float(car_node.get('current_speed', new_speed)))      # a crash result may have cost speed
            except Exception as br_err:
                traceback.print_exc()
                print(f"[HANDLING ERROR] braking: {br_err}")

        # Take this player off the pending list; rebuild budgets once everyone has chosen
        queue['speed_pending'] = [u for u in pending if u != username]

        nobody_moves = False
        if not queue['speed_pending']:
            queue['requires_turn_speed_selection'] = False
            cars = {r['owner']: r for r in file_data if r.get('CarPosition') == 'CarPosition'}
            plist = [{'username': o, 'current_speed': int(float(c.get('current_speed', 0))), 'position_number': c.get('player_number')}
                     for o, c in cars.items()]
            from game_tables import reflex_totals
            fresh = build_movement_queue(plist, queue['phase'], reflex_totals(game_dir))
            queue['players'] = fresh['players']
            queue['active_player_turn'] = fresh['active_player_turn']
            for p in queue['players']:
                p['moved_this_segment'] = False
            nobody_moves = not queue['players']          # everyone chose 0 mph

        if nobody_moves:
            PhaseProgressionManager.resolve_empty_movement(game_dir, file_data)
        else:
            write_game_file(active_filepath, file_data)

        return jsonify({'status': 'success', 'new_speed': new_speed,
                        'message': f"Speed synchronized to {new_speed} MPH.{damage_msg}"}), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': 'Internal server speed synchronization failure.'}), 500

def place_dropped_counter(file_records: list, attacker: dict, db_weapon_name: str, facing: str, username: str, phase_file: str,
                          weapon_profile: dict = None) -> list:
    """Puts a dropped weapon's counter where the weapon's facing says (rulebook p.44), into file_records. The junk dropper drops two
    debris counters instead. Returns the records added."""
    kind, weapon_name, counter_size = dropped.classify(db_weapon_name)
    if not kind:
        return []
    if weapon_profile is None:
        weapon_profile = db.get_dropped_image_by_name(weapon_name) or {}
    weapon_x_size, weapon_y_size = get_base64_image_size(base64_string=weapon_profile.get('base64_data', ""))
    ax, ay = float(attacker['local_starting_x_qty']), float(attacker['local_starting_y_qty'])
    ax_dropped, ay_dropped = project_destination(facing=facing, orientation=attacker['orientation'], x0=ax, y0=ay,
                                                 x_size=weapon_x_size, y_size=weapon_y_size)
    stem = os.path.splitext(os.path.basename(phase_file))[0]
    added = []
    if kind == 'junk':                     # the junk dropper drops two random debris counters in one 1/2" square
        ids = {c.get('id') for c in counters_in(file_records)}
        for _ in range(2):
            added.append(debris_module.make_counter('debris', ax_dropped, ay_dropped, attacker['orientation'], debris_module.DEBRIS_SIZE,
                                                    None, username, os.path.basename(phase_file), ids, why='junk dropper'))
    else:
        n_drop = 1 + sum(1 for r in file_records if r.get('DroppedWeaponAsset') == 'DroppedWeaponAsset' and str(r.get('id', '')).startswith(f"{stem}-D"))
        added.append({
            'DroppedWeaponAsset': 'DroppedWeaponAsset',
            'id': f"{stem}-D{n_drop}",
            'kind': kind,
            'name': weapon_name,
            'deployed_by': username,
            'created': re.match(r'^T\d+P\d+', stem).group(0),
            'width_px': counter_size[0],
            'length_px': counter_size[1],
            'local_starting_x_qty': ax_dropped,
            'local_starting_y_qty': ay_dropped,
            'orientation': attacker['orientation'],
        })
    for c in added:
        dropped.start_stage(c)                 # flaming oil drops as oil, a flame cloud as a paint-like cloud: each ignites 1 phase later
    file_records.extend(added)
    return added


def auto_drop_combat(game_dir: str, file_records: list, combat_file: str) -> list:
    """The start of a phase's combat, after all of that phase's movement: each car's dropped weapons on automatic drop a counter where
    the car is now - once in this phase, however far the car moved (a car that moved twice leaves a gap). A car drops only in a phase
    the movement chart gives it movement (40 mph: phases 1, 2, 3 and 5, not 4), so up to 5 times a turn; a stopped car (0 mph) drops
    once a turn, in phase 1. Returns the records added."""
    from game_tables import get_phase_movement
    game_id = os.path.basename(os.path.normpath(game_dir))
    m = re.match(r'^T(\d+)P(\d+)', os.path.basename(combat_file))
    phase = int(m.group(2)) if m else 1
    added = []
    cars = {}
    for r in file_records:
        if r.get('CarPosition') == 'CarPosition' and r.get('owner'):
            cars[r['owner']] = r
    for owner in sorted(cars):
        speed = abs(float(cars[owner].get('current_speed', 0) or 0))
        moves = (phase == 1) if speed == 0 else get_phase_movement(speed, phase) > 0
        if not moves:
            continue
        try:
            added += auto_drop_after_move(game_id, owner, file_records, combat_file)
        except Exception as ad_err:
            traceback.print_exc()
            print(f"[AUTO DROP ERROR] {owner}: {ad_err}")
    return added


def auto_drop_after_move(game_id: str, owner: str, file_records: list, phase_file: str) -> list:
    """One car's dropped weapons on automatic each drop a counter, until they run out of ammunition (rulebook p.43).
    Called once a phase, at the start of its combat (auto_drop_combat)."""
    path = player_snapshot_paths(game_id).get(owner)
    if not path or not os.path.exists(path):
        return []
    rec, wrapped = read_snapshot(path)
    if not rec or not rec.get('automatic'):
        return []
    car = next((r for r in reversed(file_records) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == owner), None)
    if not car:
        return []
    added = []
    dead = {x['id'] for x in (rec.get('damage_state') or {}).get('weapons') or [] if x.get('dp', 1) <= 0}
    for sid in rec['automatic']:
        w = weapon_info(rec, sid)
        if not w or sid in dead or not dropped.classify(w['name'])[0] or vehicle.ammo_left(rec, sid) == 0:
            continue
        load = vehicle.use_shot(rec, sid) or w['name']        # mixed ammunition: the chosen load, then whatever is left
        added += place_dropped_counter(file_records, car, load, w['facing'], owner, phase_file)
        print(f"[AUTO DROP] {owner}'s {w['name']} drops a counter ({load})")
    write_snapshot(path, rec, wrapped)
    return added


@app.route('/api/game/deploy_dropped_weapon', methods=['POST'])
@login_required
def api_deploy_dropped_weapon():
    data = request.get_json() or {}
    game_id = data.get('game_id')
    db_weapon_name = data.get('weapon_name')
    facing = data.get('facing')
    crew_id = str(data.get('crew_id', '')).strip()
    weapon_id = str(data.get('weapon_id', '')).strip()
    username = session['username']

    if not game_id or not db_weapon_name:
        return jsonify({'error': 'Missing game_id or weapon_name parameters'}), 400

    crew_title = resolve_crew_title(game_id, username, crew_id)
    if not crew_title:
        return jsonify({'error': 'Invalid or missing crew member for this action'}), 400

    # Mixed ammunition (spider mines and Spear mines in one Spear 1000): the load the player picked, else the next one loaded
    sid_m = state_weapon_id(weapon_id)
    spath_m = player_snapshot_paths(game_id).get(username)
    if sid_m and spath_m and os.path.exists(spath_m):
        srec_m, wrap_m = read_snapshot(spath_m)
        entry_m = vehicle.ammo_table(srec_m).get(sid_m) if srec_m else None
        if entry_m and entry_m.get('loads'):
            wanted = str(data.get('ammo') or '').strip()
            if wanted and not vehicle.select_load(srec_m, sid_m, wanted):
                return jsonify({'error': f'No {wanted} left in that launcher.'}), 400
            db_weapon_name = vehicle.next_load(srec_m, sid_m) or db_weapon_name
            write_snapshot(spath_m, srec_m, wrap_m)

    kind, weapon_name, counter_size = dropped.classify(db_weapon_name)
    if not kind:
        return jsonify({'error': f'"{db_weapon_name}" is not a dropped weapon this server knows.'}), 400

    try:
        # 1. Fetch item profile from database dropped_weapon specifications table
        weapon_profile = db.get_dropped_image_by_name(weapon_name)

        if not weapon_profile:
            return jsonify({'error': f'Weapon profile "{weapon_name}" not found in database blueprints.'}), 444

        game_dir = game_dir_path(game_id)
        latest_filepath = os.path.join(game_dir, GameEngine.latest_phase_file(game_dir))
        file_records = read_game_file(latest_filepath)
        attacker = next((r for r in file_records if r.get('CarPosition') == 'CarPosition' and r.get('owner') == username), None)
        if not attacker:
            return jsonify({'error': 'Could not extract deploying car layout position context.'}), 404

        ok, err = claim_combat_action(game_id, username, crew_id, weapon_id)
        if err == 'RELOADED':
            phase_complete, msg = register_combat_action(game_id, username, crew_title=crew_title, fired_names=[db_weapon_name])
            return jsonify({'status': 'success', 'reloaded': True, 'phase_complete': phase_complete,
                            'message': f'{db_weapon_name} was empty: this action loaded a spare magazine. {msg}'}), 200
        if not ok:
            return jsonify({'error': err}), 400

        # 5. The counter (or the junk dropper's debris) goes into the phase file
        place_dropped_counter(file_records, attacker, db_weapon_name, facing, username, os.path.basename(latest_filepath), weapon_profile)
        write_game_file(latest_filepath, file_records)

        phase_complete, msg = register_combat_action(game_id, username, crew_title=crew_title, fired_names=[db_weapon_name])

        return jsonify({
            'status': 'success',
            'game_file': os.path.basename(latest_filepath),
            'dropped': db_weapon_name,
            'phase_complete': phase_complete,
            'message': msg
        }), 200

    except Exception as e:
        print(f"[DROPPED WEAPON ERROR] Pipeline crash: {e}")
        return jsonify({'error': f'Internal server synchronization calculation error: {str(e)}'}), 500

def get_base64_image_size(base64_string):
    """
    Decodes a base64 string and returns a tuple of its dimensions (width, height).
    Handles both raw strings and data URI strings (e.g., 'data:image/png;base64,...')
    """
    try:
        # Clean up the string if it contains a Data URI prefix
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]

        # Decode the base64 string into raw image bytes
        image_bytes = base64.b64decode(base64_string)

        # Open the bytes as a file-like object using BytesIO
        with Image.open(BytesIO(image_bytes)) as img:
            # Extract width and height
            width, height = img.size
            return width, height

    except Exception as e:
        print(f"Error parsing image size: {e}")
        return 0, 0

# ───────────────────────────────────────── the Action Time Limit ─────────────────────────────────────────
# A game's author may set how long a player has to act (games.action_time_limit_seconds; None: no limit). The clock starts when it
# becomes the player's turn to act: when the game reaches a new step (a speed choice, a player's move, a combat phase) or another
# player acts in a step everyone takes together. There is no timer running: whenever anyone's page asks for the game state (every
# 5 seconds while a page is open), the clock is checked, and a player past the limit is skipped through the game's own actions:
#   speed choice -> no change of speed (or the least slowing the car is allowed, if it must slow)
#   movement     -> straight ahead for all the movement left in the phase, whatever is there (a bridge's edge, a wall...)
#   combat       -> no combat action
# With nobody's page open, nobody is checking: the clock of a player skipped late starts the next player's clock at that moment.
ACTION_CLOCK_FILE = 'action_clock.json'


@contextlib.contextmanager
def game_file_lock(game_id: str, name: str, timeout: float = 30.0):
    """Holds <game folder>/<name>.lock while the block runs, so only one request at a time, in any worker process,
    does the work (a threading.Lock only covers one process; a hosted server may run several).
    fcntl on Linux, msvcrt on Windows. After timeout seconds the block runs anyway rather than hang the page."""
    folder = game_dir_path(game_id)
    os.makedirs(folder, exist_ok=True)
    f = open(os.path.join(folder, f'{name}.lock'), 'a+b')
    locked = False
    try:
        deadline = time.time() + timeout
        while True:
            try:
                if os.name == 'nt':
                    import msvcrt
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
                break
            except OSError:
                if time.time() >= deadline:
                    print(f"[LOCK] {game_id}/{name}: still busy after {timeout}s; going on without it")
                    break
                time.sleep(0.05)
        yield
    finally:
        if locked:
            try:
                if os.name == 'nt':
                    import msvcrt
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(f.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
        f.close()


def combat_players_waiting(game_id: str, combat_queue: dict) -> list:
    """The players who still have to act (or pass) in this combat phase."""
    done = []
    for p in (combat_queue or {}).get('players', []):
        if not combat_phase_complete(game_id, {'players': [p]}):
            done.append(p['username'])
    return done


def players_waited_on(game_id: str):
    """(step, [usernames], phase file) the game is waiting on now: step 'speed', 'movement' or 'combat'; None when nothing is."""
    game_dir = game_dir_path(game_id)
    latest = GameEngine.latest_phase_file(game_dir) if os.path.isdir(game_dir) else None
    m = re.match(r'^T(\d+)P(\d+)([MC]?)\.txt$', latest or '')
    if not m or not m.group(3):
        return None
    records = read_game_file(os.path.join(game_dir, latest))
    if m.group(3) == 'C':
        cq = next((r for r in reversed(records) if r.get('CombatQueue') == 'CombatQueue'), None)
        waiting = combat_players_waiting(game_id, cq) if cq else []
        return ('combat', waiting, latest) if waiting else None
    mq = next((r for r in reversed(records) if r.get('MovementQueue') == 'MovementQueue'), {})
    if mq.get('speed_pending'):
        return 'speed', list(mq['speed_pending']), latest
    active = mq.get('active_player_turn')
    if active and not mq.get('complete'):
        return 'movement', [active], latest
    return None


def _act_as(username: str, view, payload: dict):
    """Runs one of the game's own action endpoints for a player who is not there. Returns (status, json)."""
    with app.test_request_context(method='POST', json=payload):
        session['username'] = username
        resp = view()
    if isinstance(resp, tuple):
        body, status = resp[0], resp[1]
    else:
        body, status = resp, getattr(resp, 'status_code', 200)
    try:
        return int(status), body.get_json()
    except Exception:
        return int(status), None


def skip_player(game_id: str, step: str, username: str) -> str:
    """Takes the default action for a player who ran out of time. Returns what was done, for the log."""
    if step == 'combat':
        st, body = _act_as(username, confirm_firing_action, {'game_id': game_id, 'crew_id': 'none', 'weapon_id': 'none'})
        return f"no combat action ({st})"
    if step == 'speed':
        st, body = _act_as(username, confirm_turn_speed, {'game_id': game_id, 'speed_change': 0})
        if st != 200:                                        # it may not keep its speed (a dead engine must slow): the least slowing allowed
            lim = get_car_speed_limits(game_id, username)
            coast = engine_coast_for(game_id, username, lim[0]) if lim else None
            if coast:
                st, body = _act_as(username, confirm_turn_speed, {'game_id': game_id, 'speed_change': coast[0]})
        return f"no change of speed ({st}{': ' + str((body or {}).get('error')) if st != 200 else ''})"
    moves = []
    for _ in range(12):                                      # straight ahead for all the movement left this phase
        state = players_waited_on(game_id)
        if not state or state[0] != 'movement' or state[1] != [username]:
            break
        entry = my_movement_entry(game_id, username)
        man = 'HALF' if entry and int(entry.get('full_remaining', 0)) == 0 and float(entry.get('half_remaining', 0)) > 0 else 'STR'
        st, body = _act_as(username, handle_game_maneuver, {'game_id': game_id, 'maneuver': man})
        if st == 200:
            st, body = _act_as(username, handle_game_confirm_move, {'game_id': game_id, 'maneuver': man})
        moves.append(f"{man} {st}")
        if st != 200:
            print(f"[ACTION TIME LIMIT] {username}'s automatic {man} was refused: {(body or {}).get('error')}")
            break
    return 'straight ahead: ' + ', '.join(moves)


def enforce_action_time_limit(game_id: str, now: float = None) -> list:
    """Checks the game's action clock, and skips whoever is past the Action Time Limit. Returns [(username, step, what was done)]."""
    game = db.get_game(game_id)
    limit = (game or {}).get('action_time_limit_seconds')
    if not game or not limit or game.get('status') != 'active':
        return []
    path = os.path.join(game_dir_path(game_id), ACTION_CLOCK_FILE)
    done = []
    with game_file_lock(game_id, 'action_clock'):
        now = time.time() if now is None else now
        state = players_waited_on(game_id)
        if not state:
            return []
        key = f"{state[2]}|{state[0]}|{','.join(sorted(state[1]))}"
        try:
            with open(path, encoding='utf-8') as f:
                clock = json.load(f)
        except (OSError, ValueError):
            clock = {}
        if clock.get('key') == key and now - float(clock.get('since', now)) >= int(limit):
            for username in state[1]:
                what = skip_player(game_id, state[0], username)
                done.append((username, state[0], what))
                print(f"[ACTION TIME LIMIT] {game_id}: {username} took longer than {limit}s to act ({state[0]}): {what}")
            state = players_waited_on(game_id)
            key = f"{state[2]}|{state[0]}|{','.join(sorted(state[1]))}" if state else ''
            clock = {}
        if clock.get('key') != key:                              # a new step, or someone acted: the clock starts now
            with open(path, 'w', encoding='utf-8') as f:
                json.dump({'key': key, 'since': now}, f)
    return done


def combat_phase_complete(game_id: str, combat_queue: dict) -> bool:
    """Done = every player has passed, or every crew member is True in the
    queue (or was already spent earlier this turn per the design snapshot)."""
    db_players = {p['username']: p for p in db.get_game_players(game_id)}
    for p in combat_queue.get('players', []):
        if p.get('passed'):
            continue
        info = db_players.get(p['username'])
        if not info or not info.get('position_number') or not info.get('design'):
            return False
        snap = os.path.join(game_dir_path(game_id),
                          f"player_{info['position_number']}_{info['design']}")
        if not os.path.exists(snap):
            return False
        recs = GameEngine.read_game_file(snap)
        if not recs:
            return False
        car = recs[0]
        used = car.get('firing_actions_used_this_turn', [])
        cw = p.get('crew_weapons_list', {})
        for m in GameEngine.get_crew_roster(car):
            if not (cw.get(m['title']) or m['id'] in used):
                return False
    return True

def describe_game_position(game_id: str) -> dict:
    game_dir = game_dir_path(game_id)
    latest = GameEngine.latest_phase_file(game_dir) if os.path.isdir(game_dir) else ''
    m = re.match(r'^T(\d+)P(\d+)([MC]?)\.txt$', latest)
    if not m:
        return {'turn': 0, 'phase': 0, 'subphase': 'Setup', 'active_player': None,
                'label': 'Waiting for game to start'}

    turn, phase, suffix = int(m.group(1)), int(m.group(2)), m.group(3)
    recs = read_game_file(os.path.join(game_dir, latest))
    mq = next((r for r in reversed(recs) if r.get('MovementQueue') == 'MovementQueue'), {})

    pending = mq.get('speed_pending', [])
    if pending:
        subphase = 'Speed Selection'      # your "Phase 0"
    elif suffix == 'C':
        subphase = 'Combat'
    elif suffix == 'M':
        subphase = 'Movement'
    else:
        subphase = 'Setup'

    active = mq.get('active_player_turn')
    label = f"Turn {turn} · Phase {phase} · {subphase}"
    if subphase == 'Movement' and active:
        label += f" · {active} to move"
    return {'turn': turn, 'phase': phase, 'subphase': subphase,
            'active_player': active, 'speed_pending': pending, 'label': label}

@app.route('/api/game/status/<game_id>', methods=['GET'])
@login_required
def game_status(game_id):
    return jsonify(describe_game_position(str(game_id).strip())), 200

def register_combat_action(game_id: str, username: str, crew_title=None,
                           fired_names=(), passed=False):
    """Marks crew/weapons used in the CombatQueue; advances the phase if everyone is done.
    Returns (phase_complete, message)."""
    game_dir = game_dir_path(game_id)
    latest = GameEngine.latest_phase_file(game_dir)
    if not latest.endswith('C.txt'):
        return False, 'The game is not in a combat phase'
    path = os.path.join(game_dir, latest)
    data = read_game_file(path)

    cq = next((e for e in reversed(data) if e.get('CombatQueue') == 'CombatQueue'), None)
    if cq is None:
        return False, 'No combat queue found in the current phase file'

    for p in cq.get('players', []):
        if p['username'] == username:
            cw = p.setdefault('crew_weapons_list', {})
            if passed:
                p['passed'] = True
            else:
                if crew_title:
                    cw[crew_title] = True
                for nm in fired_names:
                    cw[nm] = True
            break
    write_game_file(path, data)

    if combat_phase_complete(game_id, cq):
        ok, msg = PhaseProgressionManager.advance_to_next_phase_or_turn(game_id)
        return ok, msg
    return False, 'Action registered. Waiting for remaining players...'

def resolve_crew_title(game_id: str, username: str, crew_id: str):
    """Maps 'crew_N' to the crew title (e.g. 'Driver') from the player's design snapshot."""
    player = next((p for p in db.get_game_players(game_id) if p['username'] == username), None)
    if not player:
        return None
    snap = os.path.join(game_dir_path(game_id),
                        f"player_{player['position_number']}_{player['design']}")
    if not os.path.exists(snap):
        return None
    recs = GameEngine.read_game_file(snap)
    if not recs:
        return None
    return next((m['title'] for m in GameEngine.get_crew_roster(recs[0]) if m['id'] == crew_id), None)

def mark_crew_used(game_id: str, username: str, crew_id: str):
    player = next((p for p in db.get_game_players(game_id) if p['username'] == username), None)
    if not player:
        return
    snap = os.path.join(game_dir_path(game_id),
                        f"player_{player['position_number']}_{player['design']}")
    recs = GameEngine.read_game_file(snap) if os.path.exists(snap) else []
    if recs:
        used = recs[0].setdefault('firing_actions_used_this_turn', [])
        if crew_id not in used:
            used.append(crew_id)
        GameEngine.write_game_file(snap, recs)

def claim_combat_action(game_id: str, username: str, crew_id: str, weapon_id: str):
    """Validates the crew member and weapon/link, then records both as used in the
    player's design snapshot. Returns (ok, error_message)."""
    player = next((p for p in db.get_game_players(game_id) if p['username'] == username), None)
    if not player:
        return False, 'You are not a player in this game'
    snap = os.path.join(game_dir_path(game_id),
                        f"player_{player['position_number']}_{player['design']}")
    if not os.path.exists(snap):
        return False, 'Car snapshot file not found'
    recs = GameEngine.read_game_file(snap)
    if not recs:
        return False, 'Car snapshot is empty or malformed'
    car = recs[0]

    if crew_id not in {m['id'] for m in GameEngine.get_crew_roster(car)}:
        return False, 'Invalid crew member for this vehicle'
    used_crew = car.setdefault('firing_actions_used_this_turn', [])
    if crew_id in used_crew:
        return False, 'That crew member has already taken a firing action this turn'
    phase_now = GameEngine.latest_phase_file(game_dir_path(game_id))
    tm = re.match(r'^T(\d+)', phase_now or '')
    fit, why_not = crew_fit_to_fire(car, crew_id, read_game_file(os.path.join(game_dir_path(game_id), phase_now)) if phase_now else [],
                                    username, int(tm.group(1)) if tm else 0)
    if not fit:
        return False, f'{why_not}: no firing action'

    links = GameEngine.get_link_actions(car)
    singles = GameEngine.get_available_firing_actions(car)
    if weapon_id not in {a['id'] for a in links + singles}:
        return False, 'Invalid weapon for this vehicle'
    link = next((l for l in links if l['id'] == weapon_id), None)
    ids = [link['id']] + link['members'] if link else [weapon_id]   # same convention as confirm_firing_action
    used_w = car.setdefault('weapons_used_this_turn', [])
    if any(i in used_w for i in ids):
        return False, 'That weapon has already been used this turn'

    state_ids = [m for m in (link['members'] if link else []) if str(m).startswith('weapon-')] or ([state_weapon_id(weapon_id)] if state_weapon_id(weapon_id) else [])
    dead = {w['id'] for w in (car.get('damage_state') or {}).get('weapons') or [] if w.get('dp', 1) <= 0}
    if any(i in dead for i in state_ids):
        return False, 'That weapon has been destroyed'
    for sid in state_ids:                                    # each counter dropped uses a shot (an empty one with a spare magazine reloads)
        if vehicle.ammo_left(car, sid) == 0:
            if vehicle.reload(car, sid):
                used_crew.append(crew_id)
                used_w.extend(ids)
                GameEngine.write_game_file(snap, recs)
                return False, 'RELOADED'
            return False, 'That weapon is out of ammunition'
    for sid in state_ids:
        vehicle.use_shot(car, sid)

    used_crew.append(crew_id)
    used_w.extend(ids)
    GameEngine.write_game_file(snap, recs)
    return True, ''

def game_speed_limits(game: dict):
    """(min, max) starting speed the game's creator allowed."""
    lo = game.get('min_initial_speed')
    hi = game.get('max_initial_speed')
    if hi is None:
        hi = game.get('initial_speed')
    lo = 0 if lo is None else int(lo)
    hi = 60 if hi is None else int(hi)          # games saved before limits existed keep the old default
    return lo, max(lo, hi)

def design_top_speed(design_name: str):
    """A design's top speed in mph (its 'top_speed', e.g. '87.50'), or None when the design or the field cannot be read."""
    path = os.path.join(UPLOAD_FOLDER_DESIGN, os.path.basename(design_name or ''))
    if not design_name or not os.path.exists(path):
        return None
    record, _ = read_snapshot(path)
    try:
        return float(str((record or {}).get('top_speed')).strip())
    except (TypeError, ValueError):
        return None

def starting_speed_limits(game: dict, design_name: str = None):
    """(min, max, top_speed) starting speed for this design in this game: the game's range, with the maximum capped at the
    design's top speed rounded DOWN to a multiple of 5 (starting speeds go in steps of 5: 87.5 mph allows 85).
    top_speed is None when the design's top speed is unknown, and then only the game's range applies.
    max can come out below min: the design is too slow for this game."""
    lo, hi = game_speed_limits(game)
    top = design_top_speed(design_name) if design_name else None
    if top is not None:
        hi = min(hi, int(top // 5) * 5)
    return lo, hi, top

def my_movement_entry(game_id: str, username: str):
    """This player's entry in the current MovementQueue, or None."""
    game_dir = game_dir_path(game_id)
    latest = GameEngine.latest_phase_file(game_dir)
    if not latest:
        return None
    recs = read_game_file(os.path.join(game_dir, latest))
    mq = next((r for r in reversed(recs) if r.get('MovementQueue') == 'MovementQueue'), None)
    if not mq:
        return None
    return next((p for p in mq.get('players', []) if p['username'] == username), None)

def half_only_violation(entry, maneuver: str) -> bool:
    """True when the movement left is only a half move and `maneuver` is anything else."""
    if not entry:
        return False
    return (int(entry.get('full_remaining', 0)) == 0
            and float(entry.get('half_remaining', 0.0)) > 0
            and maneuver != 'HALF')

def movement_violation(entry, maneuver: str):
    """An error message if `maneuver` isn't legal for the movement budget left, else None."""
    if not entry:
        return None
    full = int(entry.get('full_remaining', 0))
    half = float(entry.get('half_remaining', 0.0))
    if maneuver == 'HALF' or maneuvers.is_half(maneuver):
        return None if half > 0 else NO_HALF_MESSAGE
    if full <= 0 < half:
        return HALF_ONLY_MESSAGE
    return None

def design_division(filename: str):
    """Budget encoded in a design's file name ('25K_Interceptor' -> 25000), or None."""
    m = re.match(r'^(\d+)K_', os.path.basename(filename or ''), re.IGNORECASE)
    return int(m.group(1)) * 1000 if m else None

def visible_design_names(username: str) -> list:
    """Design file names this player may pick: every public design, plus their own private ones."""
    public = db.get_all_designs()
    private = [d for d in db.get_designs_by_owner(username) if d['is_private'] == 1]
    seen, names = set(), []
    for d in public + private:
        if d['filename'] not in seen:
            seen.add(d['filename'])
            names.append(d['filename'])
    return names

def claimed_car_images(game_id: str) -> set:
    """Car image names already used in this game, read from the game's T1P0 file --
    the same records join_game enforces against."""
    t1p0 = os.path.join(game_dir_path(game_id), 'T1P0.txt')
    names = set()
    if os.path.exists(t1p0):
        for record in read_game_file(t1p0):
            n = {str(k).replace(' ', ''): v for k, v in record.items()}
            if n.get('CarPosition') == 'CarPosition' and n.get('car_image_name'):
                names.add(n['car_image_name'])
    return names

@app.route('/get_claimed_car_images/<game_id>', methods=['GET'])
@login_required
def get_claimed_car_images(game_id):
    try:
        return jsonify(sorted(claimed_car_images(str(game_id).strip()))), 200
    except Exception as e:
        print(f'Error reading claimed car images: {e}')
        return jsonify({'error': 'Failed to read claimed car images'}), 500

def car_dm_map(game_id: str) -> dict:
    """{username: DM} from each player's design snapshot (vehicle weight in lbs). Unknown weight counts as DM 1."""
    out = {}
    game_dir = game_dir_path(game_id)
    for p in db.get_game_players(game_id):
        dm = 1.0
        snap = os.path.join(game_dir, f"player_{p['position_number']}_{p['design']}")
        recs = GameEngine.read_game_file(snap) if os.path.exists(snap) else []
        if recs:
            for key in ('total_weight', 'weight', 'gross_weight', 'loaded_weight'):   # GUESS: real key name unknown
                if key in recs[0]:
                    try:
                        dm = dm_from_weight(float(re.sub(r'[^\d.]', '', str(recs[0][key]))))
                    except ValueError:
                        pass
                    break
            else:
                print(f"[DM] no weight found in {snap}; counting {p['username']} as DM 1")
        out[p['username']] = dm
    return out

# Paste these two functions into web_server.py (they replace the car_dm_map I gave you earlier).
# They need:  import os, re  at the top of web_server.py, and collision.py, damage.py and damage_io.py next to it.

def player_snapshot_paths(game_id: str) -> dict:
    """{username: path of that player's design snapshot in the game folder}. The snapshot holds the car's design,
    its weight (for DM) and its live damage state."""
    game_dir = game_dir_path(game_id)
    paths = {}
    for p in db.get_game_players(game_id):
        if p.get('position_number') and p.get('design'):
            paths[p['username']] = os.path.join(game_dir, f"player_{p['position_number']}_{p['design']}")
    return paths

_DRIVER_ENTRY = re.compile(r'^(?:Driver \(crew-\d+\)|.* \(crew-1\))$', re.I)


def driver_hit_hazards(reports: list, snap_paths: dict, speeds: dict, file_data: list, phase_file: str) -> None:
    """Driver injured or killed is a D2 hazard (rulebook p.13): one for each car whose driver lost damage points in these damage
    reports (collision or gunfire), with its control roll. The driver is the crew member titled Driver (else the first one)."""
    done = set()
    for rep in reports or []:
        owner = rep.get('owner')
        if not owner or owner in done or rep.get('skipped'):
            continue
        for ch in rep.get('changes') or []:
            what = str(ch.get('what', ''))
            if _DRIVER_ENTRY.match(what) and 'armor' not in what and float(ch.get('after', 0)) < float(ch.get('before', 0)):
                done.add(owner)
                killed = float(ch.get('after', 0)) <= 0
                try:
                    handling_event(snap_paths.get(owner), owner, 2, 'hazard', int(float(speeds.get(owner, 0) or 0)),
                                   'driver killed' if killed else f"driver injured ({ch.get('before')} -> {ch.get('after')} dp)",
                                   file_data, phase_file)
                except Exception as hc_err:
                    traceback.print_exc()
                    print(f"[HANDLING ERROR] driver hit: {hc_err}")
                break
    # any crew member hurt: their condition (wounded / unconscious / dead) and, with the driver out, who drives (handling.crew_status)
    crew_hit = {rep.get('owner') for rep in reports or [] if rep.get('owner') and not rep.get('skipped')
                and any(re.search(r'\(crew-\d+\)$', str(ch.get('what', ''))) for ch in rep.get('changes') or [])}
    for owner in sorted(crew_hit):
        try:
            crew_status_event(snap_paths.get(owner), owner, int(float(speeds.get(owner, 0) or 0)), file_data, phase_file)
        except Exception as crew_err:
            traceback.print_exc()
            print(f"[HANDLING ERROR] crew status: {crew_err}")


_REFLEXES_DONE = set()          # games whose players have all rolled (so the page's polling does not reread the snapshots)


def ensure_reflex_rolls(game_id: str) -> list:
    """At the start of the game every driver rolls reflexes once (handling.roll_reflexes): 1d6 + driver skill, 5 = handling class +1,
    6 or more = +2. The rolls go into a ReflexRecord in the newest phase file so every player's page animates them (ids 'T1P1M-F1', ...).
    Only in turn 1; a car that has already rolled is left alone. Returns the dice events added."""
    if game_id in _REFLEXES_DONE:
        return []
    with game_file_lock(game_id, 'reflexes'):
        game_dir = game_dir_path(game_id)
        latest = GameEngine.latest_phase_file(game_dir)
        m = re.match(r'^T(\d+)P(\d+)([MC]?)\.txt$', latest or '')
        if not m:
            return []
        if int(m.group(1)) != 1:
            _REFLEXES_DONE.add(game_id)
            return []
        paths = player_snapshot_paths(game_id)
        if not paths:
            return []
        filepath = os.path.join(game_dir, latest)
        file_data = read_game_file(filepath)
        prefix = f"{os.path.splitext(latest)[0]}-"
        first = 1 + sum(len(r.get('dice') or []) for r in file_data if r.get('ReflexRecord'))
        events, rolled_all = [], True
        for owner, path in sorted(paths.items(), key=lambda kv: kv[1]):
            if not os.path.exists(path):
                rolled_all = False
                continue
            record, wrapped = read_snapshot(path)
            if record is None:
                rolled_all = False
                continue
            ev = roll_reflexes(record, owner, damage_module_rng())
            if ev:
                write_snapshot(path, record, wrapped)
                ev['id'] = f"{prefix}F{first + len(events)}"
                events.append(ev)
                print(f"[REFLEX] {ev['caption']}")
        if events:
            file_data.append({'ReflexRecord': 'ReflexRecord', 'dice': events,
                              'results': {e['between'][0]: {'roll': e['rolls'][0], 'total': e['total'], 'bonus': e['bonus']} for e in events}})
            write_game_file(filepath, file_data)
        if rolled_all:
            _REFLEXES_DONE.add(game_id)
        return events


def crash_preview(game_id: str, username: str, maneuver: str):
    """For the maneuver preview: (why the car may only go straight or None, where a crash moves it instead or None).
    The second is {'x', 'y', 'orientation', 'notes'} - the end of the forced path, ignoring anything it may hit."""
    path = player_snapshot_paths(game_id).get(username)
    record = read_snapshot(path)[0] if path and os.path.exists(path) else None
    if not record:
        return None, None
    game_dir = game_dir_path(game_id)
    latest = GameEngine.latest_phase_file(game_dir)
    restriction = crash_motion.movement_restriction(record, latest)
    if not (record.get('pending_crash') or record.get('crash_motion')):
        return restriction, None
    recs = read_game_file(os.path.join(game_dir, latest)) if latest else []
    car = next((r for r in reversed(recs) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == username), None)
    if not car:
        return restriction, None
    x, y, h = float(car.get('local_starting_x_qty', 0)), float(car.get('local_starting_y_qty', 0)), float(car.get('orientation', 0))
    pl = crash_motion.plan(record, maneuver, h, latest)
    if pl['spec'] == maneuver:
        return restriction, None
    cx, cy, hh = maneuver_pose(pl['spec'], x * MAP_GRID + CAR_HALF_W, y * MAP_GRID + CAR_HALF_H, h)(1.0)
    ax, ay = ghost_anchor(cx, cy, hh)
    return restriction, {'x': (cx - CAR_HALF_W) / MAP_GRID, 'y': (cy - CAR_HALF_H) / MAP_GRID, 'orientation': int(round(hh)) % 360,
                         'ax': ax, 'ay': ay, 'notes': pl['notes']}


def tire_wear(snap_path: str, owner: str, points: int, why: str, speed: int, file_data: list, phase_file: str) -> None:
    """Every tire still on the car loses `points` (a controlled skid, a bootlegger, a T-stop); a tire that goes to 0 is a blowout."""
    if points <= 0 or not snap_path:
        return
    rec, wrapped = read_snapshot(snap_path)
    if rec is None:
        return
    state = vehicle.damage_state(rec)
    before = [dict(t) for t in state.get('tires') or []]
    parts = []
    for t in state.get('tires') or []:
        if t['dp'] > 0:
            t['dp'] = max(0, t['dp'] - points)
            parts.append(f"{t['id'].replace('_', ' ')} {t['dp']}" + (' DESTROYED' if t['dp'] == 0 else ''))
    write_snapshot(snap_path, rec, wrapped)
    record_side_events(file_data, phase_file, [{'kind': 'tires', 'rolls': [], 'between': [owner],
                                                'caption': f"{owner}: {why} - {points} point{'s' if points != 1 else ''} to each tire ("
                                                           + ', '.join(parts) + ')'}], why, owner)
    blown = handling_rules.destroyed_tires(before, state)
    if blown:
        handling_rules.blowout_event(snap_path, owner, blown, speed, file_data, phase_file, why=why)


def maneuver_aftermath(snap_path: str, owner: str, code: str, reverse: bool, speed: int, start_h: float, lost: bool,
                       file_data: list, phase_file: str) -> None:
    """What a maneuver leaves behind once its control roll is made (rulebook pp.10-11):
      controlled skid   the skid on the car's next move (a pending 'skid' with 'controlled'), the aimed-fire penalty for the turn,
                        and the speed it costs (taken at once)
      bootlegger        1 point to each tire, no aimed fire this turn, and - if control was kept - the second half on its next move
      T-stop            no aimed fire; from now on it skids sideways, slowing 20 mph an inch (tstop_after_move)"""
    p = maneuvers.parse(code)
    if not p or not snap_path or p['kind'] not in ('bend', 'swerve', 'bootlegger', 'tstop') or (p['kind'] in ('bend', 'swerve') and not p['skid']):
        return
    rec, wrapped = read_snapshot(snap_path)
    if rec is None:
        return
    m = re.match(r'^T(\d+)P(\d+)', phase_file or '')
    turn, key = (int(m.group(1)), f"T{m.group(1)}P{m.group(2)}") if m else (0, 'T0P0')
    travel = (float(start_h) + (180.0 if reverse else 0.0)) % 360
    decel = 0
    if p['skid']:
        info = maneuvers.SKID[p['skid']]
        handling_rules._set_fire_penalty(rec, turn, 'none' if info['fire'] is None else info['fire'])
        if not lost:
            rec.setdefault('pending_crash', []).append({
                'turn': turn, 'phase': key, 'table': 0, 'result': f"controlled skid {p['skid']}/4\"", 'kind': 'skid',
                'px': p['skid'] * 10, 'next_px': 0, 'travel_heading': travel, 'controlled': True, 'tire': info['tire'],
                'effect': f"skids {p['skid']}/4\" on its next move"})
        decel = info['decel']
    elif p['kind'] == 'bootlegger':
        handling_rules._set_fire_penalty(rec, turn, 'none')
        if not lost:
            rec.setdefault('pending_crash', []).append({'turn': turn, 'phase': key, 'table': 0, 'result': 'bootlegger reverse',
                                                        'kind': 'bootleg', 'dir': p['dir'], 'travel_heading': travel,
                                                        'effect': 'turns the rest of the way round and stops on its next move'})
    else:                                                                # T-stop
        handling_rules._set_fire_penalty(rec, turn, 'none')
        rec['crash_motion'] = {'kind': 'tstop', 'travel_heading': travel, 'since': key, 'lost': 0, 'tire_points': 0}
    write_snapshot(snap_path, rec, wrapped)
    if decel:
        handling_rules.apply_speed_delta(file_data, owner, -decel)
    if p['kind'] == 'bootlegger':
        tire_wear(snap_path, owner, 1, 'bootlegger reverse', speed, file_data, phase_file)
    if p['kind'] == 'tstop':
        tstop_after_move(snap_path, owner, 1.0, speed, file_data, phase_file)


def tstop_after_move(snap_path: str, owner: str, inches: float, speed: int, file_data: list, phase_file: str) -> None:
    """A T-stopping car has slid `inches`: it loses 20 mph per inch, and each tire 1 point per full 20 mph lost so far."""
    rec, wrapped = read_snapshot(snap_path)
    motion = (rec or {}).get('crash_motion') or {}
    if motion.get('kind') != 'tstop':
        return
    car = next((r for r in reversed(file_data) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == owner), None)
    cur = abs(int(float((car or {}).get('current_speed', 0) or 0)))
    lose = min(cur, int(maneuvers.TSTOP_DECEL_PER_INCH * inches))
    motion['lost'] = int(motion.get('lost', 0)) + lose
    due_points = motion['lost'] // 20 - int(motion.get('tire_points', 0))
    motion['tire_points'] = int(motion.get('tire_points', 0)) + max(0, due_points)
    stopped = cur - lose <= 0
    if stopped:
        rec.pop('crash_motion', None)
    else:
        rec['crash_motion'] = motion
    write_snapshot(snap_path, rec, wrapped)
    handling_rules.apply_speed_delta(file_data, owner, -lose)
    record_side_events(file_data, phase_file, [{'kind': 'tstop', 'rolls': [], 'between': [owner],
                                                'caption': f"{owner} T-stops: -{lose} mph ({cur} -> {cur - lose})" + (' and stops' if stopped else '')}],
                       'T-stop', owner)
    if due_points > 0:
        tire_wear(snap_path, owner, due_points, 'T-stop', speed, file_data, phase_file)


def hc_paths_all(game_id: str) -> dict:
    """{owner: snapshot path} for every player in the game."""
    return player_snapshot_paths(game_id)


def ghost_anchor(cx, cy, heading):
    """The preview ghost's drawing point (in inches): the rear-right corner of a car centred at (cx, cy) px - the page draws the
    ghost up and to the left of it after turning to the heading."""
    a = math.radians(heading)
    fx, fy, rx, ry = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
    return round((cx + CAR_HALF_W * rx - CAR_HALF_H * fx) / MAP_GRID, 3), round((cy + CAR_HALF_W * ry - CAR_HALF_H * fy) / MAP_GRID, 3)


def my_snapshot_and_car(game_id: str, username: str):
    """(this player's snapshot record or None, their newest CarPosition or None)."""
    path = player_snapshot_paths(game_id).get(username)
    rec = read_snapshot(path)[0] if path and os.path.exists(path) else None
    game_dir = game_dir_path(game_id)
    latest = GameEngine.latest_phase_file(game_dir)
    recs = read_game_file(os.path.join(game_dir, latest)) if latest else []
    car = next((r for r in reversed(recs) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == username), None)
    return rec, car


def ghost_for_spec(car: dict, username: str, spec: str, code: str):
    """(True, ghost node) for a move along a collision.maneuver_pose spec, or (False, why)."""
    if not car:
        return False, "Car positioning matrix was not found for the active player profile."
    x, y, h = float(car.get('local_starting_x_qty', 0)), float(car.get('local_starting_y_qty', 0)), float(car.get('orientation', 0))
    cx, cy, hh = maneuver_pose(spec, x * MAP_GRID + CAR_HALF_W, y * MAP_GRID + CAR_HALF_H, h)(1.0)
    ax, ay = ghost_anchor(cx, cy, hh)
    return True, {'ProposedCarPosition': 'ProposedCarPosition', 'player_number': car.get('player_number'), 'owner': username,
                  'local_starting_x_qty': ax, 'local_starting_y_qty': ay, 'heading': int(round(hh)) % 360,
                  'orientation': float(int(round(hh)) % 360), 'color': car.get('color', 'blue'),
                  'car_image_name': car.get('car_image_name', 'default_car.png'), 'maneuver_preview_type': code}


def engine_coast_for(game_id: str, username: str, current_speed: int):
    """(largest speed change allowed, why) when this car's engine is dead, else None (fire.engine_coast)."""
    path = player_snapshot_paths(game_id).get(username)
    record = read_snapshot(path)[0] if path and os.path.exists(path) else None
    return fire.engine_coast(record, current_speed) if record else None


def forced_speed_for(game_id: str, username: str, current_speed: int):
    """(change, why) when this car's speed change this turn is forced (spinning, rolling, two corners without tires, wrecked), else None."""
    path = player_snapshot_paths(game_id).get(username)
    record = read_snapshot(path)[0] if path and os.path.exists(path) else None
    return crash_motion.forced_speed_change(record, current_speed) if record else None


def my_car_status(game_id: str, username: str, records: list, phase_file: str = None):
    """The logged-in player's own car for the My Car box: design name, speeds and the live damage state.
    Only ever the asking player's car; None when they have no car in this game (a spectator) or its snapshot cannot be read.
    A car that has not been hit yet has no damage state in its snapshot, so one is built from the design (and not saved)."""
    if not username:
        return None
    try:
        path = player_snapshot_paths(game_id).get(username)
        if not path or not os.path.exists(path):
            return None
        record, _ = read_snapshot(path)
        if record is None:
            return None
        state = record.get('damage_state') or build_damage_state(record)
        if 'ramplate' not in state:                                   # states saved before ramplates were tracked
            state['ramplate'] = {'working': damage_rules_front(record)} if has_ramplate(record) else None
        car = next((r for r in reversed(records or []) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == username), {})
        design = os.path.basename(path).split('_', 2)[-1]
        motion = record.get('crash_motion') or {}
        return {'design': os.path.splitext(design)[0],
                'speed': car.get('current_speed'), 'top_speed': car.get('top_speed'),
                'state': state,
                'handling': record.get('hc'), 'handling_class': record.get('max_hc'),
                'reflex': record.get('reflex_roll'),
                'straight_only': crash_motion.movement_restriction(record, phase_file) if phase_file else None,
                'crash_motion': motion.get('kind'),
                'pending_crash': [e.get('result') for e in record.get('pending_crash') or [] if isinstance(e, dict)],
                'lost_two_corners': bool(record.get('lost_two_corners')),
                'wrecked': record.get('wrecked'),
                'height_note': (f"IN THE AIR {float(record['air'].get('z', 0)):.2f}\" up" if record.get('air')
                                else f"{float(record.get('z')):.2f}\" up" if float(record.get('z') or 0) else None),
                'driver_note': ('substitute driver at the wheel (+D2 a maneuver)' if record.get('substitute_driver')
                                else 'nobody able is driving' if record.get('uncontrolled')
                                else 'IN REVERSE (+D1 every maneuver)' if record.get('reverse') else None),
                'crew_conditions': {c['title']: vehicle.crew_condition(c) for c in state.get('crew') or []},
                'burning': bool(record.get('burning')),
                'ammo': [{'name': a.get('name'), 'id': wid, 'shots': a['shots'], 'mags': a.get('mags', 0)}
                         for wid, a in (state.get('ammo') or {}).items()]}
    except Exception:          # the box is a convenience: never let it break the game state the page polls
        traceback.print_exc()
        return None

def collision_dice_for_client(game_id: str) -> list:
    """The dice rolls recorded in the newest phase files - collisions (ids 'C1', 'C2', ...) and gunfire ('G1', 'G2', ...). Put it in the game state the
    page polls, next to the other fields:   'collision_rolls': collision_dice_for_client(game_id)
    The page shows each id once (see collision_dice_client.js). Several recent files are read so a roll is not lost when the
    game moves on to the next phase file before the page has polled."""
    game_dir = game_dir_path(game_id)
    files = []
    for name in os.listdir(game_dir):
        m = re.match(r'^T(\d+)P(\d+)([MC]?)\.txt$', name)
        if m:
            files.append(((int(m.group(1)), int(m.group(2)), 1 if m.group(3) == 'C' else 0), name))
    events, seen = [], set()
    for _, name in sorted(files)[-4:]:
        for rec in read_game_file(os.path.join(game_dir, name)):
            if (rec.get('CollisionRecord') or rec.get('FireRecord') or rec.get('HazardRecord') or rec.get('ControlRecord')
                    or rec.get('CrashMoveRecord') or rec.get('ReflexRecord') or rec.get('EndOfTurnRecord') or rec.get('DroppedRecord')):   # collisions (C1, ...), gunfire (G1, ...), debris/obstacles (H1, ...), control rolls and crashes (K1, ...)
                for ev in rec.get('dice') or []:
                    if ev.get('id') not in seen:
                        seen.add(ev.get('id'))
                        events.append(ev)
    return events

# ── Pedestrians (pedestrians.py): crew on foot ─────────────────────────────────────────────────────────────
def _ped_context(game_id: str, username: str):
    """(phase file name, its records, my snapshot path, my snapshot record, wrapped flag, my CarPosition) or raises ValueError."""
    game_dir = game_dir_path(game_id)
    if not os.path.isdir(game_dir):
        raise ValueError('Match room data not found.')
    latest = GameEngine.latest_phase_file(game_dir)
    if not latest:
        raise ValueError('The game has not started.')
    records = read_game_file(os.path.join(game_dir, latest))
    path = player_snapshot_paths(game_id).get(username)
    if not path or not os.path.exists(path):
        raise ValueError('You are not a player in this game.')
    rec, wrapped = read_snapshot(path)
    if rec is None:
        raise ValueError('Your car snapshot is unreadable.')
    if not isinstance(rec.get('damage_state'), dict):
        rec['damage_state'] = build_damage_state(rec)
    car = next((r for r in reversed(records) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == username), None)
    return latest, records, path, rec, wrapped, car


def _crew_title(rec: dict, crew_sid: str) -> str:
    m = pedestrians.crew_member(rec, crew_sid)
    return str((m or {}).get('title') or crew_sid)


def handgunner_skill(rec: dict, crew_sid: str) -> int:
    try:
        idx = int(str(crew_sid).split('-')[1]) - 1
        return int(float(rec.get(f'self.crew_skill_handgunner_{idx}') or 0))
    except (IndexError, ValueError):
        return 0


def pedestrian_to_hit(game_id: str, username: str, pid: str, target: str) -> dict:
    """The to-hit number for a pedestrian's hand weapon at a car (owner name) or another pedestrian (PED-... id). The same shape as
    compute_to_hit: {'possible': False, 'reason'} or {'possible': True, 'needed_roll', 'breakdown', 'breakdown_text', 'distance_inches',
    '_ped', '_weapon', '_defender', '_target_ped'}."""
    try:
        latest, records, path, rec, wrapped, car = _ped_context(game_id, username)
    except ValueError as e:
        return {'possible': False, 'reason': str(e)}
    ped = pedestrians.find(records, pid)
    if ped is None or ped.get('owner') != username:
        return {'possible': False, 'reason': 'That is not one of your pedestrians.'}
    member = pedestrians.crew_member(rec, ped['crew_id'])
    turn, phase = pedestrians.turn_phase(latest)
    if not pedestrians.able(member):
        return {'possible': False, 'reason': f"{ped['title']} is {pedestrians.condition(member)}."}
    if int(ped.get('act_turn') or 0) > turn:
        return {'possible': False, 'reason': f"{ped['title']} cannot act until turn {ped['act_turn']}."}
    if int(ped.get('fired_turn') or -1) == turn:
        return {'possible': False, 'reason': 'A pedestrian fires only once a turn.'}
    if ped.get('door'):
        return {'possible': False, 'reason': 'He is busy opening the door.'}
    w = pedestrians.weapon(ped.get('weapon'))
    if w is None:
        return {'possible': False, 'reason': 'He has no hand weapon.'}
    if int(ped.get('shots') or 0) <= 0:
        return {'possible': False, 'reason': f"His {w['name']} is empty."}
    target_ped = pedestrians.find(records, target) if pedestrians.is_ped_id(target) else None
    if target_ped is not None:
        if target_ped.get('condition') == 'dead':
            return {'possible': False, 'reason': f"{target_ped.get('title')} is already dead."}
        defender = pedestrians.as_car(target_ped, pedestrians.moved_this_turn(target_ped, turn))
        target_xy = (float(target_ped['x']), float(target_ped['y']))
    else:
        defender = next((r for r in reversed(records) if r.get('CarPosition') == 'CarPosition' and r.get('owner') == target), None)
        if defender is None:
            return {'possible': False, 'reason': 'No such target.'}
        target_xy = (float(defender['local_starting_x_qty']) + CAR_HALF_W / MAP_GRID, float(defender['local_starting_y_qty']) + CAR_HALF_H / MAP_GRID)
    if target == pid or (target_ped is None and target == username):
        return {'possible': False, 'reason': 'Pick another target.'}
    me_xy = (float(ped['x']), float(ped['y']))
    distance = math.hypot(target_xy[0] - me_xy[0], target_xy[1] - me_xy[1])
    if distance > w['range']:
        return {'possible': False, 'reason': f"Out of range: {distance:.1f}\" (a {w['name']} reaches {w['range']:g}\")."}
    if CombatGeometryEngine.is_line_of_sight_blocked(me_xy, target_xy, records):
        return {'possible': False, 'reason': 'Line of Sight blocked by map barrier.'}
    attacker = pedestrians.as_car(ped, pedestrians.moved_this_turn(ped, turn))
    breakdown = [(f"base to-hit for {w['name']}", w['to_hit'])]
    rmod = CombatModifiersEngine.calculate_range_modifier(distance)
    breakdown.append((f'range {distance:.1f}"', rmod))
    skill = handgunner_skill(rec, ped['crew_id'])
    if skill:
        breakdown.append(('handgunner skill', skill))
    if pedestrians.condition(member) == 'wounded':
        breakdown.append(('wounded', -2))
    breakdown += list(CombatModifiersEngine.movement_modifiers(attacker, defender))
    if target_ped is not None:
        breakdown += pedestrians.target_modifiers(target_ped)
    else:
        tpath = player_snapshot_paths(game_id).get(target)
        trec = read_snapshot(tpath)[0] if tpath and os.path.exists(tpath) else {}
        breakdown += vehicle.size_modifiers(trec or {}, CombatModifiersEngine.firer_arcs_of(attacker, defender))
    cloud_mod, cloud_blocks, cloud_why = dropped.line_of_fire(me_xy, target_xy, records, latest)
    if cloud_blocks and vehicle.is_laser(w['name']):
        return {'possible': False, 'reason': f"A laser cannot fire through {', '.join(cloud_why)}."}
    if cloud_mod:
        breakdown.append((f"firing through {', '.join(cloud_why)}", cloud_mod))
    vis, vis_why = conditions.visibility_modifier(conditions.load(game_dir_path(game_id)))
    if vis:
        breakdown.append((vis_why, vis))
    mods = sum(m for _, m in breakdown[1:])
    needed = w['to_hit'] - mods
    text = '; '.join(f"{why} {m}" if i == 0 else f"{why} {m:+d}" for i, (why, m) in enumerate(breakdown)) + f" => needs {needed}+ (a 2 always misses)"
    if needed > 12:
        return {'possible': False, 'reason': f"Needs {needed} or better on 2d6: this shot cannot hit.", 'needed_roll': needed,
                'breakdown': breakdown, 'breakdown_text': text, 'distance_inches': round(distance, 1)}
    return {'possible': True, 'needed_roll': max(2, needed), 'breakdown': breakdown, 'breakdown_text': text,
            'distance_inches': round(distance, 1), '_ped': ped, '_weapon': w, '_defender': defender, '_target_ped': target_ped}


def pedestrian_fire(game_id: str, username: str, pid: str, target: str) -> dict:
    """A pedestrian fires his hand weapon (combat subphase only). Rolls the shot and its damage; writes the FireRecord."""
    th = pedestrian_to_hit(game_id, username, pid, target)
    if not th.get('possible'):
        return {'error': th.get('reason') or 'That shot is not possible.'}
    game_dir = game_dir_path(game_id)
    latest = GameEngine.latest_phase_file(game_dir)
    if not latest.endswith('C.txt'):
        return {'error': 'Pedestrians fire in the combat part of a phase.'}
    file_data = read_game_file(os.path.join(game_dir, latest))
    ped = pedestrians.find(file_data, pid)
    w = th['_weapon']
    turn, phase = pedestrians.turn_phase(latest)
    rng = damage_module_rng()
    prefix = f"{os.path.splitext(latest)[0]}-"
    first = 1 + sum(len(r.get('dice') or []) for r in file_data if r.get('FireRecord'))
    target_ped = pedestrians.find(file_data, target) if th['_target_ped'] is not None else None
    tlabel = f"{target_ped['owner']}'s {target_ped['title']} (on foot)" if target_ped else target
    tplayer = target_ped['owner'] if target_ped else target
    me = f"{username}'s {ped['title']} (on foot)"
    dice = [rng.randint(1, 6), rng.randint(1, 6)]
    total, needed = sum(dice), th['needed_roll']
    hit = total != 2 and total >= needed
    events = [{'id': f"{prefix}G{first}", 'kind': 'to-hit', 'between': [username, tplayer], 'expression': '2d6', 'count': 2, 'modifier': 0,
               'rolls': dice, 'total': total, 'damage': 0, 'needed': needed, 'hit': hit,
               'caption': f"{me}'s {w['name']} at {tlabel}: needs {needed}+, rolled {total} - " + ('HIT' if hit else 'MISS')}]
    ped['shots'] = int(ped.get('shots') or 0) - 1
    ped['fired_turn'] = turn
    reports = []
    if hit:
        points, rolls, sixes, worked = pedestrians.roll_damage(w, rng)
        if target_ped is not None:
            events.append({'id': f"{prefix}G{first + 1}", 'kind': 'gunfire', 'between': [username, tplayer], 'expression': w['damage'],
                           'count': len(rolls), 'modifier': 0, 'rolls': rolls, 'total': points, 'damage': points,
                           'caption': f"{w['name']} from {me} hits {tlabel}: {worked} damage"})
            reports = apply_pedestrian_hits(game_id, target_ped, [{'points': points, 'source': 'gunfire', 'why': f"{w['name']} from {me}"}],
                                            file_data, latest, username)
        else:
            car = th['_defender']
            ccx, ccy = float(car['local_starting_x_qty']) + CAR_HALF_W / MAP_GRID, float(car['local_starting_y_qty']) + CAR_HALF_H / MAP_GRID
            side = CombatGeometryEngine.determine_relative_arc(ccx, ccy, float(car.get('orientation', 0) or 0), float(ped['x']), float(ped['y'])).lower()
            to_car = pedestrians.vehicle_points(w, points)
            note = {'full': '', 'half': ' (half damage to vehicles)', 'none': ' (no effect on a vehicle)'}[w['vs_vehicle']]
            events.append({'id': f"{prefix}G{first + 1}", 'kind': 'gunfire', 'between': [username, tplayer], 'expression': w['damage'],
                           'count': len(rolls), 'modifier': 0, 'rolls': rolls, 'total': points, 'damage': to_car, 'natural_sixes': sixes,
                           'caption': f"{w['name']} from {me} hits {tlabel}'s {side}: {worked}{note} -> {to_car} damage"})
            if to_car > 0:
                paths = player_snapshot_paths(game_id)
                reports = apply_damage_orders(paths, [{'owner': target, 'side': side, 'points': to_car, 'source': 'gunfire',
                                                       'natural_sixes': sixes if w['vs_vehicle'] == 'full' else 0,
                                                       'why': f"{w['name']} from {me}", 'roll': events[-1]['id'],
                                                       'at_pose': {k: car.get(k) for k in ('local_starting_x_qty', 'local_starting_y_qty', 'orientation')}}],
                                              phase_file=latest, file_data=file_data)
                place_damage_counters(reports, file_data, latest)
                speed_t = int(float(car.get('current_speed', 0) or 0))
                driver_hit_hazards(reports, paths, {target: speed_t}, file_data, latest)
                try:
                    handling_event(paths.get(target), target, hazard_for_gunfire(to_car), 'hazard', speed_t,
                                   f"hit by {me}'s fire ({to_car} points)", file_data, latest)
                except Exception as hc_err:
                    traceback.print_exc()
                    print(f"[HANDLING ERROR] pedestrian fire: {hc_err}")
    for ev in events:
        print(f"[DICE] {ev['id']}: {ev['caption']}")
    file_data.append({'FireRecord': 'FireRecord', 'round': turn, 'phase': phase, 'shooter': username, 'pedestrian': pid, 'target': target,
                      'weapon': w['name'], 'hit': hit, 'to_hit': {k: th.get(k) for k in ('needed_roll', 'breakdown', 'distance_inches')},
                      'shots': [{'weapon': w['name'], 'hit': hit, 'rolled': total}], 'dice': events, 'damage': reports, 'resolved': True})
    write_game_file(os.path.join(game_dir, latest), file_data)
    return {'hit': hit, 'dice': [e['id'] for e in events], 'captions': [e['caption'] for e in events]}


@app.route('/api/game/pedestrians/<game_id>', methods=['GET'])
@login_required
def pedestrian_state(game_id):
    """What the Pedestrians panel shows: my crew still inside (and whether they can get out), my crew on foot and what each can do,
    the hand weapons to choose from, and the targets."""
    username = session['username']
    try:
        latest, records, path, rec, wrapped, car = _ped_context(game_id, username)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    turn, phase = pedestrians.turn_phase(latest)
    crew = (rec.get('damage_state') or {}).get('crew') or []
    speed = abs(int(float((car or {}).get('current_speed', 0) or 0)))
    inside = [{'crew_id': c['id'], 'title': c.get('title'), 'condition': pedestrians.condition(c),
               'can_get_out': car is not None and pedestrians.able(c), 'jump': speed > 0}
              for c in crew if not c.get('outside')]
    mine = []
    for p in pedestrians.all_peds(records):
        if p.get('owner') != username:
            continue
        m = pedestrians.crew_member(rec, p['crew_id']) or {}
        w = pedestrians.weapon(p.get('weapon')) or {}
        mine.append({'id': p['id'], 'title': p.get('title'), 'x': p['x'], 'y': p['y'], 'condition': pedestrians.condition(m),
                     'dp': m.get('dp'), 'body_armor': m.get('body_armor', 0), 'impact_armor': m.get('impact_armor', 0),
                     'prone': bool(p.get('prone')), 'fallen': bool(p.get('fallen')), 'weapon': w.get('name'), 'shots': p.get('shots'),
                     'act_turn': p.get('act_turn'), 'stepped_this_phase': p.get('stepped') == f"T{turn}P{phase}",
                     'fired_this_turn': int(p.get('fired_turn') or -1) == turn, 'door_open': bool(p.get('door')),
                     'beside_car': bool(car) and pedestrians.adjacent_to_car(p, car)})
    allowed = pedestrians.design_hand_weapons(rec)
    weapons = [w for w in pedestrians.weapon_list() if not allowed or w['code'] in allowed]
    targets = [{'id': r['owner'], 'label': r['owner']} for r in records if r.get('CarPosition') == 'CarPosition' and r.get('owner') != username]
    targets = list({t['id']: t for t in targets}.values())
    targets += [{'id': p['id'], 'label': f"{p['owner']}'s {p['title']} (on foot)"} for p in pedestrians.all_peds(records)
                if p['owner'] != username and p.get('condition') != 'dead']
    return jsonify({'turn': turn, 'phase': phase, 'combat': latest.endswith('C.txt'), 'car_speed': speed, 'inside': inside,
                    'pedestrians': mine, 'weapons': weapons, 'design_weapons': bool(allowed), 'targets': targets,
                    'directions': list(pedestrians.DIRS)}), 200


@app.route('/api/game/pedestrian', methods=['POST'])
@login_required
def pedestrian_action():
    """One pedestrian action: {'game_id', 'action': 'get_out' | 'step' | 'prone' | 'stand' | 'get_in' | 'to_hit' | 'fire', 'crew_id' (get_out),
    'weapon' (get_out: a hand weapon code), 'ped_id', 'dir' (step: N, NE, E, SE, S, SW, W, NW), 'target' (to_hit / fire)}."""
    data = request.get_json() or {}
    game_id = str(data.get('game_id', '')).strip()
    action = str(data.get('action', '')).strip()
    username = session['username']
    try:
        if action in ('to_hit', 'fire'):
            if action == 'to_hit':
                th = pedestrian_to_hit(game_id, username, str(data.get('ped_id', '')), str(data.get('target', '')))
                return jsonify({k: v for k, v in th.items() if not k.startswith('_')}), 200
            out = pedestrian_fire(game_id, username, str(data.get('ped_id', '')), str(data.get('target', '')))
            return jsonify(out), (400 if out.get('error') else 200)
        latest, records, path, rec, wrapped, car = _ped_context(game_id, username)
        rng = damage_module_rng()
        events, err, extra = [], None, {}
        if action == 'get_out':
            crew_sid = str(data.get('crew_id', ''))
            if car is None:
                return jsonify({'error': 'Your vehicle is gone.'}), 400
            allowed = pedestrians.design_hand_weapons(rec)
            code = str(data.get('weapon') or (allowed[0] if allowed else pedestrians.DEFAULT_WEAPON))
            if allowed and code not in allowed:
                return jsonify({'error': 'Your design does not carry that hand weapon.'}), 400
            if allowed:                                              # one of the design's hand weapons leaves with him
                taken = [p.get('weapon') for p in pedestrians.all_peds(records) if p.get('owner') == username]
                taken += list(rec.get('hand_weapons_taken') or [])
                if taken.count(code) >= allowed.count(code):
                    return jsonify({'error': 'That hand weapon has already been taken.'}), 400
            was_driver = (vehicle.driver(rec) or {}).get('id') == crew_sid
            ped, events, err = pedestrians.get_out(records, rec, username, crew_sid, _crew_title(rec, crew_sid), car, latest, code, rng)
            if not err:
                write_snapshot(path, rec, wrapped)
                record_side_events(records, latest, events, 'pedestrian', username)
                extra = {'captions': [e['caption'] for e in events]}
                events = []
                if was_driver:                                       # nobody at the wheel: someone takes over, or it runs on uncontrolled
                    crew_status_event(path, username, abs(int(float(car.get('current_speed', 0) or 0))), records, latest)
                extra['ped_id'] = ped['id']
        else:
            pid = str(data.get('ped_id', ''))
            ped = pedestrians.find(records, pid)
            if ped is None or ped.get('owner') != username:
                return jsonify({'error': 'That is not one of your pedestrians.'}), 400
            member = pedestrians.crew_member(rec, ped['crew_id'])
            if member is None:
                return jsonify({'error': 'His crew entry is missing.'}), 400
            if action == 'step':
                events, err = pedestrians.step(records, ped, member, data.get('dir'), latest, rng)
            elif action == 'prone':
                events, err = pedestrians.go_prone(ped, member, latest)
            elif action == 'stand':
                events, err = pedestrians.stand_up(ped, member, latest, rng)
            elif action == 'get_in':
                events, done, err = pedestrians.get_in(records, ped, member, car, latest)
                if done and (vehicle.driver(rec) or {}).get('id') == member['id']:
                    rec.pop('substitute_driver', None)                    # the driver is back at the wheel
                    if pedestrians.able(member):
                        rec.pop('uncontrolled', None)
                extra = {'in': bool(done)}
            else:
                return jsonify({'error': f'Unknown action {action!r}.'}), 400
            if not err:
                write_snapshot(path, rec, wrapped)
        if err:
            return jsonify({'error': err}), 400
        record_side_events(records, latest, events, 'pedestrian', username)
        write_game_file(os.path.join(game_dir_path(game_id), latest), records)
        return jsonify(dict({'ok': True, 'captions': [e['caption'] for e in events]}, **extra)), 200   # get_out puts its own captions in extra
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': f'Pedestrian action failed: {e}'}), 500


import phase_manager as _phase_manager_module
_phase_manager_module.COMBAT_START_HOOK = auto_drop_combat


# ── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, port=8080)

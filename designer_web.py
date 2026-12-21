"""designer_web.py: runs the desktop Car Designer (python_designer.py, unchanged) inside the web server.

The designer is a tkinter program. A web server has no screen, so this module gives it a stand-in for tkinter that keeps
the widgets it builds (labels, entry boxes, dropdowns, checkboxes, buttons, pop-up windows) as plain Python objects.
  - DesignerSession.render() turns those widgets into JSON that templates/designer.html draws as a web page.
  - DesignerSession.handle() applies a change from the page (typed a value, picked from a dropdown, ticked a box,
    clicked a button) the same way tkinter would, so the designer's own traces, commands and recalculate() run.
Every number on the page therefore comes from the designer's own code. To update the web designer, copy a new
python_designer.py into this folder; it is reloaded automatically when the file changes.

One designer per logged-in player, kept in memory. After every change the design is also written to
designer_drafts/<player>.txt (the designer's own save format), so a server restart, or a request answered by another
worker process, picks up where the player left off.
"""
import ast
import itertools
import os
import sys
import threading
import time
import traceback
import types
import uuid
import importlib.util

BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
DESIGNER_FILE = os.path.join(BASE_DIR, 'python_designer.py')
DRAFT_FOLDER  = os.path.join(BASE_DIR, 'designer_drafts')
IDLE_SECONDS  = 4 * 3600          # a designer nobody has touched for this long is dropped from memory (its draft stays)

# All designer work runs under this lock: the stand-in keeps "which session is building widgets now" in one place.
# Each change takes a few milliseconds, so players do not notice waiting for each other.
_LOCK = threading.RLock()


class _Ctx:
    current = None                # the DesignerSession whose code is running


# ── The tkinter stand-in ───────────────────────────────────────────────────────────────────────────────────────────

class TclError(Exception):
    pass


class Variable:
    _default = ''

    def __init__(self, master=None, value=None, name=None):
        self._value = self._default if value is None else value
        self._traces = []

    def _raw(self):
        return self._value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value
        if getattr(self, '_tracing', False):        # Tcl: while a variable's traces run, writing it fires none
            return
        self._tracing = True
        try:
            for cb in list(self._traces):
                cb('PY_VAR', '', 'write')
        finally:
            self._tracing = False

    def trace_add(self, mode, callback):
        modes = mode if isinstance(mode, (list, tuple)) else [mode]
        if 'write' in modes:
            self._traces.append(callback)
        return f'trace{len(self._traces)}'

    def trace(self, mode, callback):
        if mode in ('w', 'write'):
            self._traces.append(callback)
        return f'trace{len(self._traces)}'

    trace_variable = trace

    def trace_remove(self, mode, cbname):
        pass

    def trace_info(self):
        return []


class StringVar(Variable):
    def get(self):
        return '' if self._value is None else str(self._value)


class IntVar(Variable):
    _default = 0

    def get(self):
        try:
            return int(self._value)
        except (TypeError, ValueError):
            try:
                return int(float(self._value))
            except (TypeError, ValueError):
                raise TclError(f'expected integer but got "{self._value}"')


class DoubleVar(Variable):
    _default = 0.0

    def get(self):
        try:
            return float(self._value)
        except (TypeError, ValueError):
            raise TclError(f'expected floating-point number but got "{self._value}"')


class BooleanVar(Variable):
    _default = False

    def get(self):
        v = self._value
        if isinstance(v, str):
            if v.strip().lower() in ('1', 'true', 'yes', 'on'):
                return True
            if v.strip().lower() in ('0', 'false', 'no', 'off', ''):
                return False
            raise TclError(f'expected boolean value but got "{v}"')
        return bool(v)


def _noop(*args, **kwargs):
    return None


class Widget:
    kind = 'widget'
    defaults = {'bg': '', 'fg': '', 'text': '', 'state': 'normal'}

    def __init__(self, master=None, *args, **kw):
        sess = _Ctx.current
        self._sess = sess
        self.id = sess.new_id() if sess else 'w0'
        if master is None and sess is not None and not isinstance(self, (Tk, Toplevel)):
            master = sess.root
        self.master = master
        self.children = []
        self.opts = {}
        self.opts.update(kw)
        self.manager = None
        self.ginfo, self.pinfo, self.plinfo = {}, {}, {}
        self._saved_grid = None
        self.binds = {}
        self.colconf, self.rowconf = {}, {}
        self.destroyed = False
        self.in_canvas = False
        if master is not None:
            master.children.append(self)
        if sess is not None:
            sess.widgets[self.id] = self

    # Anything the stand-in does not model is accepted and ignored, as a screenless tkinter would.
    def __getattr__(self, name):
        if name.startswith('__'):
            raise AttributeError(name)
        return _noop

    # geometry
    def grid(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        if not kw and self._saved_grid is not None:
            kw = dict(self._saved_grid)
        if 'row' not in kw:
            rows = [c.ginfo.get('row', 0) + c.ginfo.get('rowspan', 1) for c in (self.master.children if self.master else [])
                    if c is not self and c.manager == 'grid']
            kw['row'] = self.ginfo.get('row', max(rows) if rows else 0) if self.manager == 'grid' else (max(rows) if rows else 0)
        kw.setdefault('column', self.ginfo.get('column', 0) if self.manager == 'grid' else 0)
        merged = dict(self.ginfo) if self.manager == 'grid' else {}
        merged.update(kw)
        self.ginfo = merged
        self.manager = 'grid'

    grid_configure = grid

    def grid_remove(self):
        if self.manager == 'grid':
            self._saved_grid = dict(self.ginfo)
        self.manager = None

    def grid_forget(self):
        self._saved_grid = None
        if self.manager == 'grid':
            self.manager = None

    def grid_info(self):
        return dict(self.ginfo) if self.manager == 'grid' else {}

    def pack(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        self.pinfo = kw
        self.manager = 'pack'
        self.pack_seq = self._sess.next_seq() if self._sess else 0

    pack_configure = pack

    def pack_forget(self):
        if self.manager == 'pack':
            self.manager = None

    def place(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        self.plinfo = kw
        self.manager = 'place'

    place_configure = place

    def place_forget(self):
        if self.manager == 'place':
            self.manager = None

    def grid_slaves(self, row=None, column=None):
        out = [c for c in self.children if c.manager == 'grid' and not c.destroyed]
        if row is not None:
            out = [c for c in out if c.ginfo.get('row') == row]
        if column is not None:
            out = [c for c in out if c.ginfo.get('column') == column]
        return list(reversed(out))

    def winfo_children(self):
        return [c for c in self.children if not c.destroyed]

    def destroy(self):
        if self.destroyed:
            return
        for c in list(self.children):
            c.destroy()
        self.destroyed = True
        self.manager = None
        if self.master is not None and self in self.master.children:
            self.master.children.remove(self)
        if self._sess is not None:
            self._sess.widgets.pop(self.id, None)
            if self in self._sess.toplevels:
                self._sess.toplevels.remove(self)

    # options
    def configure(self, cnf=None, **kw):
        if isinstance(cnf, str) and not kw:
            return self.cget(cnf)
        if cnf:
            kw.update(cnf)
        self.opts.update(kw)
        return None

    config = configure

    def cget(self, key):
        if key in self.opts:
            return self.opts[key]
        if key == 'text' and isinstance(self.opts.get('textvariable'), Variable):
            return self.opts['textvariable'].get()
        return self.defaults.get(key, '')

    def __getitem__(self, key):
        return self.cget(key)

    def __setitem__(self, key, value):
        self.configure(**{key: value})

    def keys(self):
        return list(self.opts)

    # grid options of a container
    def _conf(self, store, index, option=None, **kw):
        idxs = index if isinstance(index, (list, tuple)) else [index]
        if option is not None and not kw:
            return store.get(idxs[0], {}).get(option, 0)
        if isinstance(option, dict):
            kw.update(option)
        for i in idxs:
            store.setdefault(i, {}).update(kw)
        return None

    def columnconfigure(self, index, option=None, **kw):
        return self._conf(self.colconf, index, option, **kw)

    grid_columnconfigure = columnconfigure

    def rowconfigure(self, index, option=None, **kw):
        return self._conf(self.rowconf, index, option, **kw)

    grid_rowconfigure = rowconfigure

    # events
    def bind(self, sequence=None, func=None, add=None):
        if sequence and func:
            self.binds[sequence] = func
        return 'bind'

    def bind_all(self, *args, **kw):
        return 'bind'

    # sizes: a reference widget's "y" is its grid row, and every widget is 1 row high, so the designer's delete
    # buttons (placed at the y of their row's first widget, as tall as the row) land beside their own rows.
    def winfo_y(self):
        return self.ginfo.get('row', 0) if self.manager == 'grid' else 0

    def winfo_reqheight(self):
        return 1

    def winfo_height(self):
        return 1

    def winfo_reqwidth(self):
        return 1

    def winfo_width(self):
        return 1

    def winfo_x(self):
        return 0

    def winfo_manager(self):
        return self.manager or ''

    def winfo_exists(self):
        return 0 if self.destroyed else 1

    def winfo_toplevel(self):
        w = self
        while w.master is not None and not isinstance(w, Toplevel):
            w = w.master
        return w

    def update_idletasks(self):
        pass

    def update(self):
        pass

    def after(self, ms, func=None, *args):
        if func is not None:
            func(*args)
        return 'after'

    def after_idle(self, func, *args):
        func(*args)
        return 'after'

    def mainloop(self, n=0):
        pass

    def quit(self):
        pass

    def bbox(self, *args):
        return (0, 0, 0, 0)

    def create_window(self, *args, **kw):
        w = kw.get('window')
        if w is not None:
            w.in_canvas = True
        return 1

    def title(self, text=None):
        if text is not None:
            self.opts['title'] = text
        return self.opts.get('title', '')

    def state(self, *args):
        return 'normal'


class Tk(Widget):
    kind = 'root'

    def __init__(self, *args, **kw):
        super().__init__(None)
        if self._sess is not None and self._sess.root is None:
            self._sess.root = self


class Toplevel(Widget):
    kind = 'dialog'

    def __init__(self, master=None, *args, **kw):
        super().__init__(None, **kw)
        if self._sess is not None:
            self._sess.toplevels.append(self)


class Frame(Widget):
    kind = 'frame'


class LabelFrame(Widget):
    kind = 'frame'


class Canvas(Widget):
    kind = 'frame'


class Scrollbar(Widget):
    kind = 'scrollbar'

    def set(self, *args):
        pass


class Label(Widget):
    kind = 'label'


Message = Label


class Button(Widget):
    kind = 'button'

    def invoke(self):
        cmd = self.opts.get('command')
        return cmd() if cmd else None


class Entry(Widget):
    kind = 'entry'

    def __init__(self, master=None, *args, **kw):
        super().__init__(master, **kw)
        self._text = ''

    def get(self):
        var = self.opts.get('textvariable')
        return var.get() if isinstance(var, Variable) else self._text

    def _put(self, text):
        var = self.opts.get('textvariable')
        if isinstance(var, Variable):
            var.set(text)
        else:
            self._text = text

    def insert(self, index, text):
        cur = str(self.get())
        pos = len(cur) if index in ('end', 'END') else int(index)
        self._put(cur[:pos] + str(text) + cur[pos:])

    def delete(self, first, last=None):
        cur = str(self.get())
        a = 0 if first in (0, '0') else (len(cur) if first in ('end', 'END') else int(first))
        b = a + 1 if last is None else (len(cur) if last in ('end', 'END') else int(last))
        self._put(cur[:a] + cur[b:])


Spinbox = Entry


class Checkbutton(Widget):
    kind = 'check'

    def _on_off(self):
        return self.opts.get('onvalue', 1), self.opts.get('offvalue', 0)

    def is_on(self):
        var = self.opts.get('variable')
        if not isinstance(var, Variable):
            return False
        on, _ = self._on_off()
        return str(var._raw()) == str(on) or (isinstance(var, BooleanVar) and var._raw() is True and on in (1, True))

    def invoke(self):
        var = self.opts.get('variable')
        on, off = self._on_off()
        if isinstance(var, Variable):
            if isinstance(var, BooleanVar):
                var.set(not self.is_on())
            else:
                var.set(off if self.is_on() else on)
        cmd = self.opts.get('command')
        return cmd() if cmd else None

    def select(self):
        var = self.opts.get('variable')
        if isinstance(var, Variable):
            var.set(True if isinstance(var, BooleanVar) else self._on_off()[0])

    def deselect(self):
        var = self.opts.get('variable')
        if isinstance(var, Variable):
            var.set(False if isinstance(var, BooleanVar) else self._on_off()[1])


class Radiobutton(Widget):
    kind = 'radio'

    def invoke(self):
        var = self.opts.get('variable')
        if isinstance(var, Variable):
            var.set(self.opts.get('value', ''))
        cmd = self.opts.get('command')
        return cmd() if cmd else None


class Separator(Widget):
    kind = 'separator'


class Menu(Widget):
    kind = 'menu'

    def __init__(self, master=None, *args, **kw):
        super().__init__(master, **kw)
        self.entries = []

    def add_command(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        self.entries.append({'type': 'command', **kw})

    def add_cascade(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        self.entries.append({'type': 'cascade', **kw})

    def add_separator(self, *args, **kw):
        self.entries.append({'type': 'separator'})

    def add_checkbutton(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        self.entries.append({'type': 'checkbutton', **kw})

    add_radiobutton = add_checkbutton

    def _index(self, i):
        if i in ('end', 'END', 'last'):
            return len(self.entries) - 1
        return int(i)

    def delete(self, index1, index2=None):
        if not self.entries:
            return
        a = self._index(index1)
        b = a if index2 is None else self._index(index2)
        del self.entries[a:b + 1]

    def index(self, i):
        return None if not self.entries else self._index(i)

    def entryconfigure(self, index, **kw):
        self.entries[self._index(index)].update(kw)

    entryconfig = entryconfigure

    def entrycget(self, index, option):
        return self.entries[self._index(index)].get(option, '')

    def invoke(self, index):
        cmd = self.entries[self._index(index)].get('command')
        return cmd() if cmd else None


class _setit:
    """tkinter's internal helper for OptionMenu entries: set the variable, then call the callback."""
    def __init__(self, var, value, callback=None):
        self.var, self.value, self.callback = var, value, callback

    def __call__(self, *args):
        self.var.set(self.value)
        if self.callback is not None:
            self.callback(self.value, *args)


class OptionMenu(Widget):
    """tk.OptionMenu(master, variable, value, *values, command=...): the menu holds value and values; the variable is
    left as it is (as real tkinter does)."""
    kind = 'option'

    def __init__(self, master, variable, value=None, *values, **kw):
        command = kw.pop('command', None)
        super().__init__(master, **kw)
        self.variable = variable
        self.command = command
        self.menu = Menu(self)
        self.opts['menu'] = self.menu
        for v in ((value,) + values if value is not None else values):
            self.menu.add_command(label=v, command=_setit(variable, v, command))

    def cget(self, key):
        if key == 'menu':
            return self.menu
        return super().cget(key)

    def set_menu(self, default=None, *values):
        self.menu.delete(0, 'end')
        for v in values:
            self.menu.add_command(label=v, command=_setit(self.variable, v, self.command))
        if default:
            self.variable.set(default)


class TtkOptionMenu(OptionMenu):
    """ttk.OptionMenu(master, variable, default=None, *values, command=...): the menu holds only values, and the
    variable is set to default."""
    def __init__(self, master, variable, default=None, *values, **kw):
        kw.pop('style', None)
        kw.pop('direction', None)
        super().__init__(master, variable, None, *values, **kw)
        if default is not None:
            variable.set(default)


class Combobox(Entry):
    kind = 'combo'

    def current(self, index=None):
        values = list(self.opts.get('values', ()))
        if index is None:
            return values.index(self.get()) if self.get() in values else -1
        self._put(values[index])

    def set(self, value):
        self._put(value)


class _Event:
    def __init__(self, widget):
        self.widget = widget
        self.x = self.y = self.x_root = self.y_root = 0
        self.delta = 0
        self.num = 0
        self.char = self.keysym = ''


def _messages():
    def show(kind):
        def f(title=None, message=None, **kw):
            sess = _Ctx.current
            if sess is not None:
                sess.messages.append({'kind': kind, 'title': str(title or ''), 'text': str(message or kw.get('detail', ''))})
            return 'ok'
        return f
    m = types.ModuleType('tkinter.messagebox')
    m.showinfo, m.showwarning, m.showerror = show('info'), show('warning'), show('error')
    m.askquestion = lambda *a, **k: 'no'
    m.askyesno = m.askokcancel = m.askretrycancel = lambda *a, **k: False
    m.askyesnocancel = lambda *a, **k: None
    return m


def _filedialog():
    f = types.ModuleType('tkinter.filedialog')

    def ask(*a, **k):
        sess = _Ctx.current
        return (sess.dialog_path or '') if sess is not None else ''
    f.askopenfilename = f.asksaveasfilename = ask
    f.askdirectory = lambda *a, **k: ''
    return f


_CONSTANTS = dict(
    NO=0, YES=1, FALSE=0, TRUE=1, N='n', S='s', W='w', E='e', NW='nw', SW='sw', NE='ne', SE='se', NS='ns', EW='ew',
    NSEW='nsew', CENTER='center', NONE='none', X='x', Y='y', BOTH='both', LEFT='left', TOP='top', RIGHT='right',
    BOTTOM='bottom', RAISED='raised', SUNKEN='sunken', FLAT='flat', RIDGE='ridge', GROOVE='groove', SOLID='solid',
    HORIZONTAL='horizontal', VERTICAL='vertical', NUMERIC='numeric', CHAR='char', WORD='word', BASELINE='baseline',
    INSIDE='inside', OUTSIDE='outside', SEL='sel', SEL_FIRST='sel.first', SEL_LAST='sel.last', END='end',
    INSERT='insert', CURRENT='current', ANCHOR='anchor', ALL='all', NORMAL='normal', DISABLED='disabled',
    ACTIVE='active', HIDDEN='hidden', CASCADE='cascade', CHECKBUTTON='checkbutton', COMMAND='command',
    RADIOBUTTON='radiobutton', SEPARATOR='separator', SINGLE='single', BROWSE='browse', MULTIPLE='multiple',
    EXTENDED='extended', DOTBOX='dotbox', UNDERLINE='underline', PIESLICE='pieslice', CHORD='chord', ARC='arc',
    FIRST='first', LAST='last', BUTT='butt', PROJECTING='projecting', ROUND='round', BEVEL='bevel', MITER='miter',
    MOVETO='moveto', SCROLL='scroll', UNITS='units', PAGES='pages')


def _fake_modules():
    tk = types.ModuleType('tkinter')
    ttk = types.ModuleType('tkinter.ttk')
    widgets = dict(Tk=Tk, Toplevel=Toplevel, Frame=Frame, LabelFrame=LabelFrame, Canvas=Canvas, Scrollbar=Scrollbar,
                   Label=Label, Message=Message, Button=Button, Entry=Entry, Spinbox=Spinbox, Checkbutton=Checkbutton,
                   Radiobutton=Radiobutton, Menu=Menu, OptionMenu=OptionMenu, Widget=Widget,
                   StringVar=StringVar, IntVar=IntVar, DoubleVar=DoubleVar, BooleanVar=BooleanVar, Variable=Variable,
                   TclError=TclError)
    for k, v in {**widgets, **_CONSTANTS}.items():
        setattr(tk, k, v)
    tk._setit = _setit
    tk.__all__ = list(widgets) + list(_CONSTANTS)
    tk.TkVersion = tk.TclVersion = 8.6
    for k, v in dict(Frame=Frame, LabelFrame=LabelFrame, Label=Label, Button=Button, Entry=Entry, Checkbutton=Checkbutton,
                     Radiobutton=Radiobutton, Scrollbar=Scrollbar, Separator=Separator, OptionMenu=TtkOptionMenu,
                     Combobox=Combobox, Spinbox=Spinbox, Widget=Widget).items():
        setattr(ttk, k, v)
    ttk.Style = lambda *a, **k: types.SimpleNamespace(configure=_noop, map=_noop, theme_use=_noop, lookup=lambda *a, **k: '')
    msg, fd = _messages(), _filedialog()
    sd = types.ModuleType('tkinter.simpledialog')
    sd.askstring = sd.askinteger = sd.askfloat = lambda *a, **k: None
    tk.ttk, tk.messagebox, tk.filedialog, tk.simpledialog = ttk, msg, fd, sd
    tk.constants = types.ModuleType('tkinter.constants')
    for k, v in _CONSTANTS.items():
        setattr(tk.constants, k, v)
    return {'tkinter': tk, 'tkinter.ttk': ttk, 'tkinter.messagebox': msg, 'tkinter.filedialog': fd,
            'tkinter.simpledialog': sd, 'tkinter.constants': tk.constants}


# ── Loading the designer ───────────────────────────────────────────────────────────────────────────────────────────

_MODULE = {'mod': None, 'mtime': None}


def designer_module():
    """python_designer.py, loaded with the stand-in tkinter (and reloaded when the file changes)."""
    with _LOCK:
        mtime = os.path.getmtime(DESIGNER_FILE)
        if _MODULE['mod'] is not None and _MODULE['mtime'] == mtime:
            return _MODULE['mod']
        fakes = _fake_modules()
        saved = {k: sys.modules.get(k) for k in fakes}
        sys.modules.update(fakes)                       # only while the designer's own imports run
        try:
            spec = importlib.util.spec_from_file_location('python_designer_web', DESIGNER_FILE)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        finally:
            for k, v in saved.items():
                if v is None:
                    sys.modules.pop(k, None)
                else:
                    sys.modules[k] = v
        mod.webbrowser = types.SimpleNamespace(open=_noop, open_new=_noop, open_new_tab=_noop)
        _MODULE.update(mod=mod, mtime=mtime)
        return mod


# ── One player's designer ─────────────────────────────────────────────────────────────────────────────────────────

class DesignerSession:
    def __init__(self, username, draft_text=None):
        self.username = username
        self.token = uuid.uuid4().hex
        self.widgets, self.toplevels, self.messages = {}, [], []
        self.root = None
        self.dialog_path = ''
        self.pdf = None
        self.filename = ''                      # the design file in uploads/designs this was opened from or saved to
        self.is_private = False
        self.last_used = time.time()
        self._ids = itertools.count(1)
        self._seq = itertools.count(1)
        mod = designer_module()
        self.version = getattr(mod, '__file__', '')
        with self.running():
            self.app = mod.Python_Designer()
            self.app.end_pdf = self._capture_pdf
            if draft_text:
                self._load_text(draft_text)
        self.messages.clear()

    def new_id(self):
        return f'w{next(self._ids)}'

    def next_seq(self):
        return next(self._seq)

    class _Running:
        def __init__(self, sess):
            self.sess = sess

        def __enter__(self):
            _LOCK.acquire()
            self.prev, _Ctx.current = _Ctx.current, self.sess
            return self.sess

        def __exit__(self, *exc):
            _Ctx.current = self.prev
            _LOCK.release()
            return False

    def running(self):
        """Runs designer code with this session's widgets (and holds the lock)."""
        self.last_used = time.time()
        return DesignerSession._Running(self)

    # files ──
    def _capture_pdf(self, pdf, output_name=''):
        self.pdf = bytes(pdf.output())

    def _load_text(self, text):
        path = os.path.join(DRAFT_FOLDER, f'_load_{uuid.uuid4().hex}.txt')
        os.makedirs(DRAFT_FOLDER, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        try:
            self.app.menu_file_new()
            self.app.current_file_path = path
            self.app.load_record(path)
        finally:
            self.app.current_file_path = ''
            try:
                os.remove(path)
            except OSError:
                pass

    def record_text(self):
        """The design in the designer's own file format (what File > Save writes)."""
        path = os.path.join(DRAFT_FOLDER, f'_save_{uuid.uuid4().hex}.txt')
        os.makedirs(DRAFT_FOLDER, exist_ok=True)
        with self.running():
            keep = self.app.current_file_path
            self.app.current_file_path = path
            try:
                self.app.save_record(path)
            finally:
                self.app.current_file_path = keep
        try:
            with open(path, encoding='utf-8') as f:
                return f.read()
        finally:
            try:
                os.remove(path)
            except OSError:
                pass

    def load_text(self, text):
        with self.running():
            self._load_text(text)

    def new_design(self):
        with self.running():
            self.app.menu_file_new()
        self.filename, self.is_private = '', False

    def make_pdf(self):
        self.pdf = None
        with self.running():
            self.app.menu_file_print()
        return self.pdf

    def call_menu(self, name):
        """Help menu items (their text comes back as messages)."""
        allowed = {'how': 'menu_help_how_does_this_work', 'new': 'menu_help_whats_new',
                   'next': 'menu_help_whats_next', 'about': 'menu_help_about'}
        with self.running():
            getattr(self.app, allowed[name])()

    def total_cost(self):
        """The design's total cost as the designer shows it (0 when it cannot be read)."""
        with self.running():
            w = getattr(self.app, 'label_total_cost', None)
            try:
                return int(float(str(w.cget('text')).replace(',', '') or 0)) if w is not None else 0
            except ValueError:
                return 0

    def validity_warnings(self):
        """What the designer's Design Validity row says (too heavy, too many spaces...), as a list."""
        out = []
        with self.running():
            for name in ('label_valid_spaces', 'label_valid_weight', 'label_valid_accessories', 'label_valid_ammo_qty'):
                w = getattr(self.app, name, None)
                text = str(w.cget('text')).strip() if w is not None and w.manager else ''
                if text:
                    out.append(text)
        return out

    def close_dialog(self, dialog_id):
        """The X of a pop-up window (its changes are not applied, as when closing the desktop pop-up)."""
        with self.running():
            for t in list(self.toplevels):
                if t.id == dialog_id:
                    t.destroy()
                    return ''
        return ''

    # the page ──
    def handle(self, widget_id, action, value=None):
        """Apply one change from the page, the way tkinter would. Returns an error message, or ''."""
        with self.running():
            w = self.widgets.get(widget_id)
            if w is None or w.destroyed:
                return 'That item is no longer on the screen.'
            if str(w.cget('state')) == 'disabled':
                return ''
            try:
                if action == 'set' and isinstance(w, Entry):
                    if str(w.cget('state')) != 'readonly':
                        w._put('' if value is None else str(value))
                        for seq in ('<Return>', '<FocusOut>', '<KeyRelease>'):
                            if seq in w.binds:
                                w.binds[seq](_Event(w))
                elif action == 'select' and isinstance(w, OptionMenu):
                    w.menu.invoke(int(value))
                elif action == 'toggle' and isinstance(w, (Checkbutton, Radiobutton)):
                    w.invoke()
                elif action == 'click' and isinstance(w, Button):
                    w.invoke()
                elif action == 'click' and '<Button-1>' in w.binds:
                    w.binds['<Button-1>'](_Event(w))
                else:
                    return 'That change is not understood.'
            except Exception as e:                       # the desktop designer would print this and carry on
                traceback.print_exc()
                return f'The designer hit an error: {e}'
        return ''

    def _node(self, w):
        o = w.opts
        n = {'id': w.id, 'k': w.kind}
        if w.manager == 'grid':
            g = w.ginfo
            n['g'] = [int(g.get('row', 0)), int(g.get('column', 0)), int(g.get('rowspan', 1)), int(g.get('columnspan', 1)),
                      str(g.get('sticky', ''))]
        elif w.manager == 'pack':
            n['p'] = [str(w.pinfo.get('side', 'top')), str(w.pinfo.get('fill', 'none')), w.pack_seq]
        elif w.manager == 'place':
            n['pl'] = [int(w.plinfo.get('y', 0) or 0), int(w.plinfo.get('height', 1) or 1)]
        for key in ('bg', 'fg', 'width'):
            if o.get(key) not in (None, ''):
                n[key] = o[key]
        font = o.get('font')
        if font and 'bold' in str(font):
            n['bold'] = 1
        if str(o.get('state', 'normal')) in ('disabled', 'readonly'):
            n['state'] = str(o.get('state'))
        if w.kind in ('label', 'button', 'check', 'radio'):
            n['text'] = str(w.cget('text'))
        if w.kind in ('entry', 'combo'):
            n['value'] = str(w.get())
            if '<Button-1>' in w.binds:
                n['clickable'] = 1
            if w.kind == 'combo':
                n['options'] = [str(v) for v in o.get('values', ())]
        if w.kind == 'check':
            n['on'] = 1 if w.is_on() else 0
        if w.kind == 'option':
            n['value'] = str(w.variable.get())
            n['options'] = [[i, str(e.get('label', ''))] for i, e in enumerate(w.menu.entries) if e.get('type') == 'command']
        if w.kind == 'separator':
            n['orient'] = str(o.get('orient', 'horizontal'))
        if w.kind in ('frame', 'root', 'dialog'):
            kids = [self._node(c) for c in w.children
                    if not c.destroyed and c.kind not in ('menu', 'scrollbar')
                    and (c.manager is not None or c.in_canvas)
                    and not (c.manager == 'place' and c.kind != 'button')]
            n['c'] = kids
            mins = {int(i): int(v.get('minsize', 0) or 0) for i, v in w.colconf.items() if (v.get('minsize') or 0)}
            if mins:
                n['cols'] = mins
            if w.kind == 'dialog':
                n['title'] = str(o.get('title', ''))
        return n

    def render(self):
        with self.running():
            main = self._node(self.root) if self.root is not None else {'k': 'root', 'c': []}
            dialogs = [self._node(t) for t in self.toplevels if not t.destroyed]
            messages, self.messages = self.messages, []
        return {'token': self.token, 'main': main, 'dialogs': dialogs, 'messages': messages,
                'filename': self.filename, 'is_private': self.is_private,
                'version': str(getattr(self.app, 'datestamp', ''))}


# ── Sessions, one per player ──────────────────────────────────────────────────────────────────────────────────────

_SESSIONS = {}


def _draft_path(username):
    safe = ''.join(ch if ch.isalnum() or ch in '-_' else '_' for ch in username)
    return os.path.join(DRAFT_FOLDER, f'{safe}.txt')


def _draft_meta_path(username):
    return _draft_path(username)[:-4] + '.meta'


def save_draft(sess):
    """The design as it stands, so it survives a restart (and another worker process can rebuild it)."""
    try:
        text = sess.record_text()
        os.makedirs(DRAFT_FOLDER, exist_ok=True)
        path = _draft_path(sess.username)
        tmp = f'{path}.{os.getpid()}.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write(text)
        os.replace(tmp, path)
        meta = _draft_meta_path(sess.username)
        with open(meta + '.tmp', 'w', encoding='utf-8') as f:
            f.write(repr({'token': sess.token, 'filename': sess.filename, 'is_private': sess.is_private}))
        os.replace(meta + '.tmp', meta)
    except Exception:
        traceback.print_exc()


def _read_draft(username):
    try:
        with open(_draft_path(username), encoding='utf-8') as f:
            text = f.read()
    except OSError:
        return None, {}
    try:
        with open(_draft_meta_path(username), encoding='utf-8') as f:
            meta = ast.literal_eval(f.read())
    except (OSError, ValueError, SyntaxError):
        meta = {}
    return text, meta


def get_session(username, token=None):
    """This player's designer. A designer missing from this process (a restart, or another worker answered the last
    request) is rebuilt from the player's draft. Returns (session, rebuilt: bool)."""
    with _LOCK:
        now = time.time()
        for name, s in list(_SESSIONS.items()):
            if now - s.last_used > IDLE_SECONDS:
                _SESSIONS.pop(name, None)
        sess = _SESSIONS.get(username)
        draft_text, meta = (None, {})
        if sess is None or (token and token != sess.token):
            draft_text, meta = _read_draft(username)
        if sess is not None and token and token != sess.token and meta.get('token') != token:
            return sess, False                                  # an old tab: show it the current designer
        if sess is None or (token and token != sess.token and meta.get('token') == token):
            try:
                sess = DesignerSession(username, draft_text)
            except Exception:
                traceback.print_exc()
                sess = DesignerSession(username)               # a draft that will not load: start clean
            sess.filename = meta.get('filename', '') or ''
            sess.is_private = bool(meta.get('is_private', False))
            _SESSIONS[username] = sess
            if token:
                sess.token = token                              # the page keeps working without a reload
            return sess, True
        return sess, False


def reset_session(username):
    with _LOCK:
        _SESSIONS.pop(username, None)

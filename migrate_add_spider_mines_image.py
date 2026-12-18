"""
Adds the dropped image spider_mines.bmp (the counter for 'Spear 1000 MD - Spider Mine', dropped.py): a copy of mines.bmp with a red
border and legs at the corners, as spider mines can be told apart from a distance. Lies beneath the cars (z_layer -1). Leaves an
existing spider_mines.bmp alone, so an image uploaded through the admin page wins. Safe to run more than once.
"""
import base64
import datetime
import os
import sqlite3
from io import BytesIO

from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'carwars.db')


def migrate():
    conn = sqlite3.connect(DB_PATH)
    if conn.execute("SELECT 1 FROM dropped_images WHERE name = 'spider_mines.bmp'").fetchone():
        print('spider_mines.bmp already exists.')
        return
    row = conn.execute("SELECT base64_data FROM dropped_images WHERE name = 'mines.bmp'").fetchone()
    if not row:
        print('mines.bmp not found: upload it first.')
        return
    img = Image.open(BytesIO(base64.b64decode(row[0]))).convert('RGB')
    w, h = img.size
    d = ImageDraw.Draw(img)
    red = (220, 0, 0)
    d.rectangle([0, 0, w - 1, h - 1], outline=red, width=2)
    for x0, y0, x1, y1 in ((0, 0, w // 3, h // 3), (w - 1, 0, w - 1 - w // 3, h // 3),
                           (0, h - 1, w // 3, h - 1 - h // 3), (w - 1, h - 1, w - 1 - w // 3, h - 1 - h // 3)):
        d.line([x0, y0, x1, y1], fill=red, width=2)
    buf = BytesIO()
    img.save(buf, format='BMP')
    conn.execute('INSERT INTO dropped_images (name, base64_data, uploaded_at, z_layer) VALUES (?, ?, ?, -1)',
                 ('spider_mines.bmp', base64.b64encode(buf.getvalue()).decode('ascii'), datetime.datetime.now().isoformat()))
    conn.commit()
    conn.close()
    print(f'spider_mines.bmp added ({w}x{h}).')


if __name__ == '__main__':
    migrate()

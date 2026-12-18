# Sample WSGI file for PythonAnywhere.
#
# On the Web tab, open the "WSGI configuration file" link (something like
# /var/www/<username>_pythonanywhere_com_wsgi.py), delete what is there, and
# paste this in. Change PROJECT_DIR to the folder you put the server in.
#
# This file is not used when you run the server on your own computer.

import os
import sys

PROJECT_DIR = '/home/YOUR_USERNAME/CarWarsOnlineWebServer'

if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)
os.chdir(PROJECT_DIR)          # the server uses absolute paths, but this is harmless and helps any old relative one

from web_server import app as application  # noqa: E402

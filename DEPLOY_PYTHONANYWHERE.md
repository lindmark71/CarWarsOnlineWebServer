# Putting the Car Wars server on PythonAnywhere

## 1. On this computer (once)
1. Commit and push to GitHub. Many of the game modules (fire.py, dropped.py, vehicle.py, ...)
   are not in git yet, and the server will not start without them.
2. `.gitignore` keeps secret_key.txt, credentials.json, carwars.db, games/, pdfs/ out of git.

## 2. Account
1. Sign up at https://www.pythonanywhere.com (a free "Beginner" account is enough to try it).
   Your address will be https://YOURNAME.pythonanywhere.com

## 3. Get the code (a Bash console: Consoles tab > Bash)
    git clone https://github.com/lindmark71/CarWarsOnlineWebServer.git
    cd CarWarsOnlineWebServer
    mkvirtualenv carwars --python=python3.13
    pip install -r requirements.txt

## 4. Copy the data files (Files tab > Upload)
Into /home/YOURNAME/CarWarsOnlineWebServer/ :
- carwars.db (car images, dropped-weapon pictures, designs and maps lists)
- credentials.json, only if you want the same player accounts there
Do NOT copy secret_key.txt; the server makes its own.
Your carwars.db already has every migration in it, so there is nothing to run.
(Do not run create_database.py there: option 2 of its menu deletes everything.)

## 5. The web app (Web tab)
1. Add a new web app > Manual configuration > Python 3.13.
2. Virtualenv: /home/YOURNAME/.virtualenvs/carwars
3. Source code and Working directory: /home/YOURNAME/CarWarsOnlineWebServer
4. Open the WSGI configuration file link, replace its contents with pythonanywhere_wsgi.py
   from this folder, and change YOUR_USERNAME.
5. Turn on "Force HTTPS".
6. Reload. Error and server logs are linked on the same tab.

## 6. Later updates
    cd ~/CarWarsOnlineWebServer && git pull && pip install -r requirements.txt
then Reload on the Web tab (and run any new migrate_*.py).

## Things to know
- A free web app stops after a month unless you press "Run until 3 months from today" on the Web tab.
- Free accounts can only reach an allowlist of internet sites; check that api.twilio.com is
  on it before relying on text messages.
- Players' pages poll every few seconds; one free worker handles a small group.

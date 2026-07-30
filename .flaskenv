# Flask configuration for 'flask run' command
# FLASK_APP: Entry point file
# FLASK_ENV: development = debug ON (auto-reload + error pages)
#            production  = debug OFF
# FLASK_DEBUG: 1 = ON, 0 = OFF
#
# Priority: FLASK_DEBUG overrides FLASK_ENV
#   FLASK_ENV=development + FLASK_DEBUG=0 → debug OFF (FLASK_DEBUG wins)
#   FLASK_ENV=production  + FLASK_DEBUG=1 → debug ON  (FLASK_DEBUG wins)
#   FLASK_ENV=development + FLASK_DEBUG not set → debug ON (FLASK_ENV applies)

FLASK_APP=app.py
FLASK_ENV=development
FLASK_DEBUG=1
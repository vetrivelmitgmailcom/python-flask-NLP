from flask import Flask
from flask_wtf import CSRFProtect
from App.Exceptions import CSRFInitException

csrf = CSRFProtect()

def init_CSRFProtect(app: Flask) -> None:
    try:
        app.secret_key = app.config["CSRF_SECRET_KEY"]
        csrf.init_app(app)
    except Exception as e:
        raise CSRFInitException("CSRF protection failed to initialise.", cause=e) from e
from flask import Blueprint, render_template, jsonify
from App.Helper import Config
from App.Services import get_logger

index_bp = Blueprint('index', __name__)
logger = get_logger(__name__)


@index_bp.route('/')
def index() -> str | tuple:
    try:
        return render_template('index.html', app_env=Config.APP_ENV)
        
    except Exception as e:
        logger.exception("Failed to render index.html page; Error : %s", e)
        return jsonify({"message": "Something went wrong, please contact admin"}), 500


@index_bp.route('/favicon.ico')
def favicon() -> tuple:
    return '', 204
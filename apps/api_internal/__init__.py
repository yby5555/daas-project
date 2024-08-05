from flask import Blueprint

api = Blueprint('internal_api', __name__)

from . import (
    daas
        )

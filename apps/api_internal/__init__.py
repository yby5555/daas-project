from flask import Blueprint

api = Blueprint('internal_api', __name__)

from . import (
        enterprise,
        role,
        company_user,
        organization,
        )

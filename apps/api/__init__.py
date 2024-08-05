
from flask import Blueprint

api = Blueprint('api', __name__)

ROLE_ERROR = 10000

from . import (
        authentication,
        company,
        company_user,
        connector,
        department,
        individual_user,
        permission,
        role,
        download,
        )


import ujson

from flask import Response
from flask.json import dumps


def jsonify(*args, **kwargs):
    """Create a JSON response with ujson"""

    if args and kwargs:
        raise TypeError("jsonify() behavior undefined when passed both args and kwargs")
    elif len(args) == 1:  # single args are passed directly to dumps()
        data = args[0]
    else:
        data = args or kwargs

    try:
        dumped = ujson.dumps(data, ensure_ascii=False)
    except TypeError:
        dumped = dumps(data, ensure_ascii=False)

    resp = Response(dumped, mimetype='application/json')
    return resp

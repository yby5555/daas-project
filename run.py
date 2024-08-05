from gevent import monkey

# Monkey patch to support coroutine
# Must be at the start of the whole app
monkey.patch_all()

import os
import sys

curPath = os.path.abspath(os.path.dirname(__file__))
rootPath = os.path.split(curPath)[0]
sys.path.append(rootPath)


import click
from gevent.pywsgi import WSGIServer

from apps.app import app


@click.command()
@click.option('--port')
def main(port):
    if port is None:
        port = app.config['PORT']
    else:
        port = int(port)

    if app.debug:
        from werkzeug import run_simple

        run_simple(
            hostname=app.config['HOST'],
            port=port,
            application=app,
            use_reloader=True,
            use_debugger=True
        )
        return

    http_server = WSGIServer((app.config['HOST'], port), app)
    http_server.serve_forever()


if __name__ == '__main__':
    main()


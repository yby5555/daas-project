#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    run_mcp.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2026, Tungee
    :date created: 2026-01-21, 15:32:43
    :python version: 3.7
"""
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

from apps.app_mcp import app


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


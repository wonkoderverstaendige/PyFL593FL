#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Created on 21 Apr 2015 21:40
@author: <'Ronny Eichler'> ronny.eichler@gmail.com

Run webserver connecting to USB, send command/response from/to browser via websocket.
"""

import argparse
import logging
try:
    from .web.web_repl.server import main as run_server
    from .web.runtime import run_server_with_device
    from .core.Devices import USB, Dummy
    from .core.constants import LOG_LVL_VERBOSE
except ImportError:  # pragma: no cover - script execution fallback
    from web.web_repl.server import main as run_server
    from web.runtime import run_server_with_device
    from core.Devices import USB, Dummy
    from core.constants import LOG_LVL_VERBOSE


def main(argv=None):
    parser = argparse.ArgumentParser('Mini REPL for FL593FL laser diode driver eval board.')
    parser.add_argument('-d', '--dummy', help='Use dummy device instead of USB connection.', action='store_true')
    parser.add_argument('-v', '--verbose', help='Enable packet-level logging.', action='store_true')
    parser.add_argument('-p', '--port', help="Port for web server.", type=int, default=8889)

    cli_args = parser.parse_args(argv)

    logging.addLevelName(LOG_LVL_VERBOSE, "VERBOSE")
    logging.basicConfig(level=LOG_LVL_VERBOSE if cli_args.verbose else logging.DEBUG,
                        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)
    logger.info("Starting web REPL in %s mode on port %s", "dummy" if cli_args.dummy else "usb", cli_args.port)
    run_server_with_device(
        run_server=run_server,
        use_dummy=cli_args.dummy,
        port=cli_args.port,
        usb_class=USB,
        dummy_class=Dummy,
    )


if __name__ == '__main__':
    main()

#!/usr/bin/env python
"""Simplified chat demo for websockets.
"""

import logging
import os
import os.path
import tornado.escape
import tornado.ioloop
import tornado.options
import tornado.web
import tornado.websocket
try:
    from ..service import process_ws_message
except ImportError:  # pragma: no cover - script execution fallback
    from web.service import process_ws_message

from tornado.options import define, options

try:
    define("port", default=8889, help="run on the given port", type=int)
except Exception:
    pass
try:
    define("debug", default=False, help="run in debug mode")
except Exception:
    pass


class Application(tornado.web.Application):
    def __init__(self):
        handlers = [
            (r"/", MainHandler),
            (r"/chatsocket", ChatSocketHandler),
        ]
        settings = dict(
            cookie_secret=os.environ.get("FL593FL_COOKIE_SECRET", "dev-only-insecure-secret"),
            template_path=os.path.join(os.path.dirname(__file__), "templates"),
            static_path=os.path.join(os.path.dirname(__file__), "static"),
            xsrf_cookies=True,
            compiled_template_cache=False,
        )
        tornado.web.Application.__init__(self, handlers, **settings)


class MainHandler(tornado.web.RequestHandler):
    def get(self):
        # TODO: Render last notes
        # TODO: Get full update of device to start fully parameterized
        self.render("index.html")  # , messages=ChatSocketHandler.cache


class ChatSocketHandler(tornado.websocket.WebSocketHandler):
    waiters = set()
    cache = []
    cache_size = 5
    device = None

    def get_compression_options(self):
        # Non-None enables compression with default options
        return {}

    def open(self):
        logging.info("New client connected")
        ChatSocketHandler.waiters.add(self)

    def on_close(self):
        logging.info("Client closed connection")
        ChatSocketHandler.waiters.remove(self)

    @classmethod
    def update_cache(cls, item):
        cls.cache.append(item)
        if len(cls.cache) > cls.cache_size:
            cls.cache = cls.cache[-cls.cache_size:]

    @classmethod
    def send_updates(cls, item):
        logging.debug("sending message to {} clients".format(len(cls.waiters)))
        for waiter in cls.waiters:
            try:
                waiter.write_message(item)
            except Exception:
                logging.error("Error sending message", exc_info=True)

    def on_message(self, message):
        logging.debug("Got message {}".format(message))
        assert self.device is not None

        response = process_ws_message(self.device, message, logger=logging.getLogger(__name__))

        ChatSocketHandler.update_cache(response)
        ChatSocketHandler.send_updates(response)


def main(device=None, port=None):
    app = Application()
    app.listen(port if port is not None else options.port)
    ChatSocketHandler.device = device
    tornado.ioloop.IOLoop.current().start()


if __name__ == "__main__":
    tornado.options.parse_command_line()
    main()

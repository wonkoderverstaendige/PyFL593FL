#!/usr/bin/env python

import json
from collections import namedtuple

from tornado.testing import AsyncHTTPTestCase, gen_test
from tornado.websocket import websocket_connect

from PyFL593FL.web.web_ui import server as web_ui_server
from PyFL593FL.web.web_repl import server as web_repl_server


Packet = namedtuple("Packet", "channel op_type op_code end_code data string")


class DummyDevice:
    def transceive(self, command, unpack=False):
        if not unpack:
            return command
        return Packet(channel=0, op_type=1, op_code=0, end_code=0, data="FL593", string=command)


class WebUiSocketIntegrationTest(AsyncHTTPTestCase):
    def get_app(self):
        web_ui_server.ChatSocketHandler.device = DummyDevice()
        web_ui_server.ChatSocketHandler.waiters = set()
        web_ui_server.ChatSocketHandler.cache = []
        return web_ui_server.Application()

    @gen_test
    async def test_modern_envelope_roundtrip(self):
        ws_url = self.get_url("/chatsocket").replace("http", "ws", 1)
        ws = await websocket_connect(ws_url)
        ws.write_message(json.dumps({
            "type": "command",
            "id": "ws-test-1",
            "payload": {"command": "STATUS READ MODEL"},
        }))

        message = await ws.read_message()
        ws.close()

        response = json.loads(message)
        assert response["type"] == "response"
        assert response["ok"] is True
        assert response["id"] == "ws-test-1"
        assert response["payload"]["data"] == "FL593"

    @gen_test
    async def test_bad_payload_returns_error(self):
        ws_url = self.get_url("/chatsocket").replace("http", "ws", 1)
        ws = await websocket_connect(ws_url)
        ws.write_message(json.dumps({"foo": "bar"}))

        message = await ws.read_message()
        ws.close()

        response = json.loads(message)
        assert response["type"] == "response"
        assert response["ok"] is False
        assert response["error"]["code"] == "bad_request"


class WebReplSocketIntegrationTest(AsyncHTTPTestCase):
    def get_app(self):
        web_repl_server.ChatSocketHandler.device = DummyDevice()
        web_repl_server.ChatSocketHandler.waiters = set()
        web_repl_server.ChatSocketHandler.cache = []
        return web_repl_server.Application()

    @gen_test
    async def test_legacy_body_payload_roundtrip(self):
        ws_url = self.get_url("/chatsocket").replace("http", "ws", 1)
        ws = await websocket_connect(ws_url)
        ws.write_message(json.dumps({"body": "STATUS READ MODEL"}))

        message = await ws.read_message()
        ws.close()

        response = json.loads(message)
        assert response["type"] == "response"
        assert response["ok"] is True
        assert response["payload"]["data"] == "FL593"

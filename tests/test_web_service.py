#!/usr/bin/env python

import json
from collections import namedtuple

from PyFL593FL.web.protocol import parse_client_message
from PyFL593FL.web.service import process_ws_message


Packet = namedtuple("Packet", "channel op_type op_code end_code data string")


class DummyDevice:
    def __init__(self, should_fail=False):
        self.should_fail = should_fail

    def transceive(self, command, unpack=False):
        if self.should_fail:
            raise ValueError("dummy transceive error")
        if not unpack:
            return command
        return Packet(channel=0, op_type=1, op_code=0, end_code=0, data="FL593", string=command)


def test_parse_client_message_modern_envelope():
    msg = json.dumps({
        "type": "command",
        "id": "abc123",
        "payload": {"command": "STATUS READ MODEL"},
    })
    parsed = parse_client_message(msg)
    assert parsed["id"] == "abc123"
    assert parsed["payload"]["command"] == "STATUS READ MODEL"


def test_parse_client_message_legacy_formats():
    parsed_cmd = parse_client_message(json.dumps({"command": "STATUS READ MODEL"}))
    assert parsed_cmd["payload"]["command"] == "STATUS READ MODEL"

    parsed_body = parse_client_message(json.dumps({"body": "STATUS READ MODEL"}))
    assert parsed_body["payload"]["command"] == "STATUS READ MODEL"

    parsed_raw = parse_client_message("STATUS READ MODEL")
    assert parsed_raw["payload"]["command"] == "STATUS READ MODEL"


def test_process_ws_message_success():
    device = DummyDevice()
    message = json.dumps({"command": "STATUS READ MODEL"})
    response_json = process_ws_message(device, message)
    response = json.loads(response_json)
    assert response["type"] == "response"
    assert response["ok"] is True
    assert response["payload"]["data"] == "FL593"
    assert response["response"]["data"] == "FL593"


def test_process_ws_message_parse_error():
    device = DummyDevice()
    response_json = process_ws_message(device, json.dumps({"foo": "bar"}))
    response = json.loads(response_json)
    assert response["type"] == "response"
    assert response["ok"] is False
    assert response["error"]["code"] == "bad_request"


def test_process_ws_message_device_error():
    device = DummyDevice(should_fail=True)
    message = json.dumps({"command": "STATUS READ MODEL"})
    response_json = process_ws_message(device, message)
    response = json.loads(response_json)
    assert response["type"] == "response"
    assert response["ok"] is False
    assert "dummy transceive error" in response["error"]["message"]

#!/usr/bin/env python

"""Shared websocket protocol helpers for web runtimes.

Supports the modern envelope format and legacy payload formats during migration.
"""

import json
import time
import uuid


def parse_client_message(message):
    """Return normalized request payload from websocket input."""
    if isinstance(message, bytes):
        message = message.decode("utf-8", errors="replace")

    req_id = str(uuid.uuid4())
    command = None

    if isinstance(message, str):
        stripped = message.strip()
        if stripped.startswith("{"):
            payload = json.loads(stripped)
        else:
            payload = {"command": stripped}
    elif isinstance(message, dict):
        payload = message
    else:
        raise ValueError("Unsupported websocket message type")

    if isinstance(payload, dict):
        req_id = str(payload.get("id", req_id))

        if payload.get("type") == "command":
            inner = payload.get("payload", {})
            if isinstance(inner, dict):
                command = inner.get("command")

        command = command or payload.get("command") or payload.get("body")

    if not command or not isinstance(command, str):
        raise ValueError("No command found in websocket message")

    return {
        "id": req_id,
        "type": "command",
        "payload": {"command": command.strip()},
    }


def build_response(request_id, packet_dict):
    """Create modern response envelope and retain legacy fields for compatibility."""
    return {
        "id": request_id,
        "type": "response",
        "ok": True,
        "timestamp": int(time.time() * 1000),
        "payload": packet_dict,
        "response": packet_dict,
    }


def build_error(request_id, message, code="bad_request"):
    """Create error envelope for websocket clients."""
    return {
        "id": request_id,
        "type": "response",
        "ok": False,
        "timestamp": int(time.time() * 1000),
        "error": {
            "code": code,
            "message": message,
        },
    }

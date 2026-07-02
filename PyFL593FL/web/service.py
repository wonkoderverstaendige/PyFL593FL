#!/usr/bin/env python

"""Shared service helpers for web websocket handlers."""

import json
import logging

try:
    from .protocol import parse_client_message, build_response, build_error
except ImportError:  # pragma: no cover - script execution fallback
    from protocol import parse_client_message, build_response, build_error


def process_ws_message(device, raw_message, logger=None):
    """Process one websocket message and return a JSON response string."""
    request_id = "unknown"
    log = logger or logging.getLogger(__name__)

    try:
        request = parse_client_message(raw_message)
        request_id = request["id"]
        command = request["payload"]["command"]
        packet = device.transceive(command, unpack=True)
        packet_dict = packet._asdict() if hasattr(packet, "_asdict") else packet
        return json.dumps(build_response(request_id, packet_dict))
    except Exception as error:
        log.error("Failed to process websocket message", exc_info=True)
        return json.dumps(build_error(request_id, str(error)))

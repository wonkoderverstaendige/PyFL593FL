#!/usr/bin/env python

"""Tests for Python 3 compatibility fixes in core modules."""

from collections import namedtuple

from PyFL593FL.core.Devices import Dummy
from PyFL593FL.core.Channels import StatusChannel
from PyFL593FL.core.constants import FLAG_ON, FLAG_OFF, NUM_ALARMS, CMD_ALARM


Packet = namedtuple("packet", "channel op_type op_code end_code data string")


# ── Dummy device ──────────────────────────────────────────────────────────────

def test_dummy_accepts_config_arg():
    """FL593FL passes config=1 positionally; Dummy must accept and ignore it."""
    dev = Dummy(1)
    assert dev is not None


def test_dummy_default_no_args():
    with Dummy() as dev:
        assert dev is not None


# ── update_alarms ─────────────────────────────────────────────────────────────

def _make_alarm_response(flags_str):
    return Packet(channel=0, op_type=1, op_code=CMD_ALARM, end_code=0,
                  data=flags_str, string="")


class _AlarmDevice:
    """Minimal device stub that returns a fixed alarm response string.

    Channel.read() calls transceive(command) without unpack=True and passes
    the returned string through unpack_string(), so we must return a valid
    protocol response string: 'STATUS READ ALARM OK <flags>'.
    """
    def __init__(self, flags_str):
        self._flags = flags_str

    def transceive(self, command, unpack=False):
        response_str = "STATUS READ ALARM OK {}".format(self._flags)
        if unpack:
            from PyFL593FL.core.util import unpack_string
            return unpack_string(response_str)
        return response_str


def test_update_alarms_all_off():
    sc = StatusChannel(0)
    flags = chr(FLAG_OFF) * 8
    sc.device = _AlarmDevice(flags)
    sc.update_alarms()
    assert all(v is False for v in sc.alarm_states.values())


def test_update_alarms_all_on():
    sc = StatusChannel(0)
    flags = chr(FLAG_ON) * 8
    sc.device = _AlarmDevice(flags)
    sc.update_alarms()
    for n in range(8):
        assert sc.alarm_states[n] is True


def test_update_alarms_short_data_does_not_raise():
    """Data shorter than NUM_ALARMS must not raise IndexError."""
    sc = StatusChannel(0)
    sc.device = _AlarmDevice(chr(FLAG_ON) * 3)
    sc.update_alarms()
    assert len(sc.alarm_states) == NUM_ALARMS
    for n in range(3, NUM_ALARMS):
        assert sc.alarm_states[n] is False

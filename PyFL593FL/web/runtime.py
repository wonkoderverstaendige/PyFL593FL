#!/usr/bin/env python

"""Runtime helpers for web launchers."""


def run_server_with_device(run_server, use_dummy, port, usb_class, dummy_class):
    """Instantiate the requested device interface and run a web server."""
    device_class = dummy_class if use_dummy else usb_class
    with device_class() as dev:
        run_server(dev, port=port)

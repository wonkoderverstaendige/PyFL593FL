# PyFL593FL

Python/PyUSB interface to the [FL593FL](http://www.teamwavelength.com/products/product.php?part=154)  evaluation board for the TeamWavelength [FL500](http://www.teamwavelength.com/products/product.php?part=147) laser diode driver.

USB communication is handled by PyUSB, which can operate with several backends, i.e. libusb-0.1, libusb-1.0 or OpenUSB. Any of these should do the job as the grimy details are thankfully hidden away.

## Project Status

This project is being modernized to Python 3.12+ with uv-based environment and dependency management.
The web interface is the primary path; the Qt path is currently secondary and legacy.

## Quick Start (uv)

1. Install uv: https://docs.astral.sh/uv/
2. Sync dependencies from pyproject.toml:

  uv sync

3. Start web UI against the dummy device:

  uv run fl593fl-web-ui --dummy --port 8889

4. Open http://localhost:8889

For CLI bring-up:

  uv run fl593fl-cli --dummy

To use real hardware, make sure a libusb backend is installed and available.
On Windows, `uv sync` now pulls in `libusb-package` automatically.
If you just want to test the software stack without hardware, keep using `--dummy`.

For web REPL variant:

  uv run fl593fl-web-repl --dummy --port 8889

# User Interface

## Command lines

The module ships with a basic REPL CLI. In most cases, this is enough to toggle the Remote (software) Enable and configure channel setpoints and limits, while modulation is applied externally (TTL/analog modulation).

## QtGUI

For more detailed interactions, a Qt4 interface with basic controls allows the same functions comfortably.

<p align="center">
  <img
src="https://github.com/wonkoderverstaendige/PyFL593FL/blob/master/docs/interface_client.png?raw=true"
alt="PyQt4 client screenshot"/>
</p>

## WebUI

To allow for remote operation, a tornado webserver provides a browser based interface.

<p align="center">
  <img
src="https://github.com/wonkoderverstaendige/PyFL593FL/blob/master/docs/webui.png?raw=true"
alt="WebUI client screenshot"/>
</p>

# Installation

At minimum, PyUSB is required, see below. Tornado is required for the web interface and pyserial is required for serial-oriented support code.

Dependency management now uses uv + pyproject.toml. The legacy setup.py path is kept only for compatibility with older tooling.

## Windows

To install the driver, use [Zadig](http://zadig.akeo.ie/) and install a libusb-win32 driver as per instructions (For this exact model: vendor id: 0x1a45, product id: 0x2001). Very easy. Then install [PyUSB](https://github.com/walac/pyusb).

After USB driver setup:

  uv sync

## Linux

Use the resources/42-fl593fl-eval-board.rules udev file for access without super user rights.

After udev rule setup:

  uv sync

### Libusb
Installing on distributions using apt goes something along the lines of:

    $ sudo apt-get install libusb-dev
  
Or for specifically installing libusb-1.0 at the time of writing:

    $ sudo apt-get install libusb-1.0-0-dev

### PyUSB

Many distributions pull the old 0.x branch when using their package manager, but the 1.0.0+ version of PyUSB is
required. As the latter is a pure python library, installing from the github repo should work just fine:

    $ git clone https://github.com/walac/pyusb.git
    $ cd pyusb
    $ python setup.py install

For this project, prefer uv-managed dependencies instead:

  uv sync
 
 
# Future

- [X] Browser based interface
- [ ] Replace the current directly coupled Qt interface with a separate server, handling the USB interface, and a Qt based
client. The two communicate via ZMQ.
- [ ] Easy time-stamped note taking
- [ ] Realtime display and recording via microcontroller
- [ ] Full calibration suite

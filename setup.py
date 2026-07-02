#!/usr/bin/env python

"""Compatibility setup.py.

Modern builds/installations should use pyproject.toml via uv or pip.
This file remains for legacy tooling that still invokes setup.py directly.
"""

from setuptools import setup


setup()


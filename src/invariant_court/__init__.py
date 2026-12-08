# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
"""Invariant Court: rule on AI-generated edge cases one at a time."""

__version__ = "0.1.0"

try:  # filled in by task IC-02
    from .invariants import invariant, invariants_of  # noqa: F401
except ImportError:  # pragma: no cover
    pass

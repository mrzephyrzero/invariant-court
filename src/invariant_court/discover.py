# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero

from __future__ import annotations

import importlib
import inspect
from collections.abc import Callable
from typing import get_type_hints

from hypothesis.strategies import SearchStrategy, from_type


class TargetError(Exception):
    """Raised when a target cannot be loaded due to specification or availability issues."""


def load_target(spec: str) -> Callable:
    """Load a target function from a module attribute specification."""
    parts = spec.split(":")
    if len(parts) != 2 or not all(parts):
        raise TargetError(f"Invalid spec {spec!r}")

    module_name, attribute_name = parts

    try:
        module = importlib.import_module(module_name)
    except ImportError as exc:
        raise TargetError(f"Cannot import module {module_name!r}") from exc

    try:
        attribute = getattr(module, attribute_name)
    except AttributeError as exc:
        raise TargetError(f"Attribute {attribute_name!r} not found in module {module_name!r}") from exc

    if not callable(attribute):
        raise TargetError(f"Attribute {attribute_name!r} is not callable")

    return attribute


def strategies_for(func: Callable[..., object]) -> dict[str, SearchStrategy]:
    """Build Hypothesis strategies from type hints of a function's parameters."""
    sig = inspect.signature(func)
    type_hints = get_type_hints(func)

    result = {}
    for param_name in sig.parameters:
        param = sig.parameters[param_name]
        if param.annotation is inspect.Parameter.empty:
            raise TargetError(f"Parameter {param_name!r} has no type annotation")
        hint = type_hints[param_name]
        result[param_name] = from_type(hint)

    return result

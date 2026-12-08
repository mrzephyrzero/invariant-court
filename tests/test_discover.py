# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import pytest
from hypothesis.strategies import SearchStrategy

from invariant_court.discover import TargetError, load_target, strategies_for


def test_load_target():
    import shop

    assert load_target("shop:average") is shop.average


@pytest.mark.parametrize(
    "spec", ["shop", "shop:", ":average", "shop:nope", "no_such_module_xyz:f", "shop:average:x"]
)
def test_bad_specs_raise_target_error(spec):
    with pytest.raises(TargetError):
        load_target(spec)


def test_non_callable_raises():
    with pytest.raises(TargetError):
        load_target("shop:__doc__")


def test_strategies_from_type_hints():
    import shop

    strats = strategies_for(shop.cart_total)
    assert set(strats) == {"prices", "discount_percent"}
    assert all(isinstance(s, SearchStrategy) for s in strats.values())


def test_missing_annotation_names_the_parameter():
    import shop

    with pytest.raises(TargetError, match="x"):
        strategies_for(shop.untyped)

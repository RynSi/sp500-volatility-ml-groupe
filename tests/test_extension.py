"""Check the H13 transfer and nested VIX-offset estimator on known small cases."""
import numpy as np
import pandas as pd
import pytest

from course_research.extension import anchored_forecast, h4_equal
from course_research.h13_memory import weighted_memories


def test_h13_exact_recency_warmup_and_sign():
    x = np.arange(1., 12.)
    half_life, window = 3, 5
    mean, energy = weighted_memories(x, half_life, window=window)
    weights = np.exp2(-np.arange(window) / half_life)
    assert np.isnan(mean[:window-1]).all()
    assert mean[-1] == pytest.approx(np.average(x[-window:][::-1], weights=weights))
    assert energy[-1] == pytest.approx(np.average(x[-window:][::-1]**2, weights=weights))
    negative_mean, same_energy = weighted_memories(-x, half_life, window=window)
    np.testing.assert_array_equal(mean, -negative_mean)
    np.testing.assert_array_equal(energy, same_energy)


def test_h13_mutating_future_and_missing_memory():
    r = np.linspace(-.01, .01, 300)
    revised = r.copy()
    revised[280:] *= 100
    before, after = weighted_memories(r, 60), weighted_memories(revised, 60)
    np.testing.assert_array_equal(before[0][:280], after[0][:280])
    np.testing.assert_array_equal(before[1][:280], after[1][:280])
    r[220] = np.nan
    assert np.isnan(weighted_memories(r, 5)[0][-1])


def test_nested_constant_and_weighted_average():
    train = pd.DataFrame({"y": [2., 4., 9.], "vix_variance": [1., 2., 3.], "constant": 1.})
    valid = train.copy()
    f0, scale0 = anchored_forecast(train, valid, [])
    f1, _ = anchored_forecast(train, valid, ["constant"])
    assert scale0 == pytest.approx((2 + 2 + 3) / 3)
    np.testing.assert_allclose(f0, f1)
    np.testing.assert_equal(h4_equal([1., 2.], [2., 3.], [3., 4.]), [2., 3.])

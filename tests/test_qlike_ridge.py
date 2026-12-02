"""Algebraic fixtures only. No prices, market labels or archive retraining."""

import numpy as np
import pytest
from numpy.testing import assert_allclose

from course_research.qlike_ridge import _profile, fit_qlike_ridge
from volatility_ml.models import qlike


def test_profile_matches_full_loss_and_finite_differences():
    x = np.array([[-1., 0.5], [0.2, 1.], [1.3, -0.5], [0.7, 0.1]])
    target = np.array([2., 4., 1., 3.])
    baseline = np.array([1., 2., 4., 3.])
    z = np.log(target) - np.log(baseline)
    slopes = np.array([0.3, -0.2])
    penalty, step = 0.1, 1e-5
    j, gradient, hessian, a = _profile(x, z, slopes, penalty)
    forecast = baseline * np.exp(a + x @ slopes)
    assert_allclose(np.mean(target / forecast), 1.)
    assert_allclose(j, qlike(target, forecast).mean() + penalty * (slopes @ slopes) / 2 + z.mean())
    perturbed = [(_profile(x, z, slopes + d, penalty), _profile(x, z, slopes - d, penalty))
                 for d in step * np.eye(len(slopes))]
    assert_allclose(gradient, [(plus[0] - minus[0]) / (2 * step) for plus, minus in perturbed], atol=1e-9)
    assert_allclose(hessian, np.column_stack([(plus[1] - minus[1]) / (2 * step)
                                              for plus, minus in perturbed]), atol=1e-9)
    assert np.linalg.eigvalsh(hessian)[0] >= penalty


def test_analytic_constant_ratio_and_rebasing():
    x = np.array([[-1., 3.], [0., 3.], [2., 3.]])
    baseline = np.array([1., 2., 4.])
    model = fit_qlike_ridge(x, 3 * baseline, baseline, penalty=0.1)
    assert_allclose(model.coefficients, 0.)
    assert_allclose(model.intercept, np.log(3))
    incoming = [[100., 3.]]
    assert_allclose(model.predict(incoming, [7.]), [21.])
    assert_allclose(model.scaler.mean_, x.mean(axis=0))
    scaled = fit_qlike_ridge(x, 3e90 * baseline, 1e90 * baseline, penalty=0.1)
    assert_allclose(scaled.predict(incoming, [7e90]), [21e90])


def test_fits_nonconstant_optimum_and_refuses_bad_targets():
    x = np.array([[-2.], [-1.], [1.], [2.]])
    target = np.array([1., 1.5, 3., 4.])
    baseline = np.ones(4)
    model = fit_qlike_ridge(x, target, baseline, penalty=0.05)
    assert model.coefficients[0] > 0
    assert model.gradient_max < 1e-6
    assert np.mean(qlike(target, model.predict(x, baseline))) < np.mean(qlike(target, np.full(4, target.mean())))
    with pytest.raises(ValueError, match="target"):
        fit_qlike_ridge(x, [0., 1., 1., 1.], baseline, penalty=0.05)
    with pytest.raises(ValueError, match="penalty"):
        fit_qlike_ridge(x, target, baseline, penalty=0.)

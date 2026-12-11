import sys
import types

import numpy as np
import pytest

from ..varfuncs import Power


@pytest.mark.parametrize(
    ("power", "expected"),
    [
        (1.0, [1.0, 1.0, 1.0]),
        (2.0, [2.0, 4.0, 6.0]),
        (3.0, [3.0, 12.0, 27.0]),
    ],
)
def test_power_deriv_does_not_import_approx_fprime_cs(monkeypatch, power, expected):
    """Power.deriv should only import approx_fprime, not unused approx_fprime_cs."""
    statsmodels_mod = types.ModuleType("statsmodels")
    statsmodels_mod.__path__ = []
    tools_mod = types.ModuleType("statsmodels.tools")
    tools_mod.__path__ = []
    numdiff_mod = types.ModuleType("statsmodels.tools.numdiff")

    def fake_approx_fprime(x, f, epsilon=1e-6):
        x = np.asarray(x, dtype=float)
        n = x.size
        jac = np.zeros((n, n), dtype=float)
        f0 = f(x)
        for i in range(n):
            dx = np.zeros(n, dtype=float)
            dx[i] = epsilon
            jac[:, i] = (f(x + dx) - f0) / epsilon
        return jac

    numdiff_mod.approx_fprime = fake_approx_fprime
    tools_mod.numdiff = numdiff_mod
    statsmodels_mod.tools = tools_mod

    monkeypatch.setitem(sys.modules, "statsmodels", statsmodels_mod)
    monkeypatch.setitem(sys.modules, "statsmodels.tools", tools_mod)
    monkeypatch.setitem(sys.modules, "statsmodels.tools.numdiff", numdiff_mod)

    mu = np.array([1.0, 2.0, 3.0])
    deriv = Power(power=power).deriv(mu)
    np.testing.assert_allclose(deriv, expected, rtol=1e-4)

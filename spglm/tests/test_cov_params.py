"""
Tests for `LikelihoodModelResults.cov_params`.

GH#37: the `l1`/`l1_cvxopt_cp` optimizer branch referenced `nan_dot`,
which was never defined in spglm (it originally came from
`statsmodels.tools.tools`), so calling `cov_params` on a results object
carrying such optimizer settings raised ``NameError: name 'nan_dot' is
not defined``.
"""

import numpy as np

from ..family import Gaussian
from ..glm import GLM


class TestCovParams:
    def setup_method(self):
        rng = np.random.default_rng(42)
        self.y = rng.normal(size=(20, 1))
        self.X = np.column_stack([np.ones(20), rng.normal(size=(20, 2))])

    def test_cov_params_default(self):
        results = GLM(self.y, self.X, family=Gaussian()).fit()
        cov = results.cov_params()
        assert cov.shape == (3, 3)

    def test_cov_params_r_matrix(self):
        results = GLM(self.y, self.X, family=Gaussian()).fit()
        cov = results.cov_params(r_matrix=np.eye(3))
        assert cov.shape == (3, 3)
        np.testing.assert_allclose(cov, results.cov_params())

    def test_cov_params_no_undefined_nan_dot(self):
        # GH#37: an optimizer entry of "l1" must not route through the
        # undefined `nan_dot` name (NameError on the previous code).
        results = GLM(self.y, self.X, family=Gaussian()).fit()
        results.mle_settings = {"optimizer": "l1"}
        cov = results.cov_params(r_matrix=np.eye(3))
        assert cov.shape == (3, 3)
        np.testing.assert_allclose(cov, results.cov_params())

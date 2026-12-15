#!/usr/bin/env python3

import copy
import os

import numpy as np
import pytest

from . import lab2

TEST_DIRECTORY = os.path.dirname(__file__)


# =====================================================================
# Predefined Helper Functions (Reference / Oracle Implementations)
# =====================================================================


def lin_reg(X, th, th0):
    return np.dot(X, th) + th0


def mse(X, Y, th, th0):
    return np.mean((Y - lin_reg(X, th, th0)) ** 2, axis=0, keepdims=True)


def ridge_analytic(X, Y, lam):
    n, d = X.shape
    xm = np.mean(X, axis=0, keepdims=True)
    ym = np.mean(Y, axis=0, keepdims=True)
    Z = X - xm
    T = Y - ym
    if lam == 0:
        th = np.linalg.lstsq(Z, T, rcond=None)[0]
    else:
        th = np.linalg.solve(Z.T @ Z + n * lam * np.eye(d), Z.T @ T)
    th_0 = ym - np.dot(xm, th)
    return th, th_0


def make_splits(X, Y, n_splits):
    """Return seeded k-fold splits as (X_train, Y_train, X_val, Y_val)."""
    n = X.shape[0]
    if (
        not isinstance(n_splits, (int, np.integer))
        or isinstance(n_splits, (bool, np.bool_))
        or not 2 <= n_splits <= n
    ):
        raise ValueError("n_splits must be an integer between 2 and the number of rows")
    if Y.shape[0] != n:
        raise ValueError("X and Y must have the same number of rows")
    indices = np.random.default_rng(0).permutation(n)
    folds = np.array_split(indices, n_splits)
    split_datasets = []
    for i, val_idx in enumerate(folds):
        train_idx = np.concatenate(folds[:i] + folds[i + 1 :])
        split_datasets.append(
            (X[train_idx, :], Y[train_idx, :], X[val_idx, :], Y[val_idx, :])
        )
    return split_datasets


# =====================================================================
# Comparison Helpers
# =====================================================================


def compare_arrays(result, expected, eps=1e-3):
    if isinstance(expected, np.ndarray):
        assert isinstance(result, np.ndarray), (
            f"Expected np.ndarray, got {type(result).__name__}"
        )
        assert result.shape == expected.shape, (
            f"Shape mismatch: expected {expected.shape}, got {result.shape}"
        )
    assert np.allclose(result, expected, atol=eps), (
        f"Values do not match.\nExpected:\n{expected}\nGot:\n{result}"
    )


def assert_not_modified(original, snapshot):
    if isinstance(original, np.ndarray):
        assert np.array_equal(original, snapshot), "be careful not to modify the input!"
    else:
        assert original == snapshot, "be careful not to modify the input!"


# =====================================================================
# Tests
# =====================================================================


def test_lin_reg_analytic_small():
    X = np.array(
        [,
 ,
        ]
    ).T
    Y = np.array([[1, 2.2, 2.8, 4.1]]).T
    X_copy = copy.deepcopy(X)
    Y_copy = copy.deepcopy(Y)

    expected = np.array(
        [
            [0.99],
            [0.05],
        ]
    )
    compare_arrays(lab2.lin_reg_analytic(X, Y), expected)
    assert_not_modified(X, X_copy)
    assert_not_modified(Y, Y_copy)


def test_cross_validate_small():
    X = np.array(
        [,
 ,
 ,
 ,
        ]
    ).T
    Y = np.array([[1, 3, 3, 4, 7, 6, 7, 7]]).T
    X_copy = copy.deepcopy(X)
    Y_copy = copy.deepcopy(Y)

    n_splits = 3
    lam = 0.1
    expected = 2.5240604037134156

    res = lab2.cross_validate(X, Y, n_splits, lam, ridge_analytic, mse)
    compare_arrays(res, expected)
    assert_not_modified(X, X_copy)
    assert_not_modified(Y, Y_copy)


@pytest.mark.parametrize(
    "lam, expected",
    [
        (0.2, 2.0048230032987404),
        (0.3, 1.8376243528041645),
    ],
)
def test_cross_validate_lambdas(lam, expected):
    X = np.array(
        [,
 ,
 ,
 ,
        ]
    ).T
    Y = np.array([[1, 3, 3, 4, 7, 6, 7, 7]]).T
    X_copy = copy.deepcopy(X)
    Y_copy = copy.deepcopy(Y)

    res = lab2.cross_validate(X, Y, 3, lam, ridge_analytic, mse)
    compare_arrays(res, expected)
    assert_not_modified(X, X_copy)
    assert_not_modified(Y, Y_copy)

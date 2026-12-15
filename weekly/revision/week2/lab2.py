import numpy as np
import torch


import numpy as np


### Predefined functions.
### You don't need to know this in detail for the homework, but feel free to peruse it.

# Note that from SP25 Homework 1, this function has changed to
# match the X in nxd notation.
def lin_reg(X, th, th0):
    '''
    X: n x d array
    th: d x 1 array
    th0: scalar
    '''
    return np.dot(X, th) + th0

def mse(X, Y, th, th0):
    '''
    X: n x d array
    Y: n x 1 array
    th: d x 1 array
    th0: scalar
    '''
    return np.mean((Y - lin_reg(X, th, th0)) ** 2, axis=0, keepdims=True)

def ridge_analytic(X, Y, lam):
    n, d = X.shape
    xm = np.mean(X, axis=0, keepdims=True)   # 1 x d
    ym = np.mean(Y, axis=0, keepdims=True)   # 1 x 1
    Z = X - xm                               # n x d
    T = Y - ym                               # n x 1
    if lam == 0:
        th = np.linalg.lstsq(Z, T, rcond=None)[0]
    else:
        th = np.linalg.solve(Z.T @ Z + n * lam * np.eye(d), Z.T @ T)
    # th_0 account for the centering
    th_0 = (ym - np.dot(xm, th))           # 1 x 1
    return th, th_0

def make_splits(X, Y, n_splits):
    """Return seeded k-fold splits as (X_train, Y_train, X_val, Y_val)."""
    n = X.shape[0]
    if (not isinstance(n_splits, (int, np.integer))
            or isinstance(n_splits, (bool, np.bool_))
            or not 2 <= n_splits <= n):
        raise ValueError("n_splits must be an integer between 2 and the number of rows")
    if Y.shape[0] != n:
        raise ValueError("X and Y must have the same number of rows")
    indices = np.random.default_rng(0).permutation(n)
    folds = np.array_split(indices, n_splits)
    split_datasets = []
    for i, val_idx in enumerate(folds):
        train_idx = np.concatenate(folds[:i] + folds[i + 1:])
        split_datasets.append((X[train_idx, :], Y[train_idx, :],
                               X[val_idx, :], Y[val_idx, :]))
    return split_datasets


def linear_regression(X,y):
    return np.linalg.inv(X.T@X)@(X.T@y)

def mse(X,y):
    theta,theta0=linear_regression(X,y)
    print(theta,theta0)
    return np.mean((theta-theta0)**2,keepdims=True)


def lin_reg_analytic(X, Y):
    return np.linalg.inv(X.T@X)@(X.T@y)


X = np.array([[1], [2], [3], [4]])
Y = np.array([[2], [7], [-3], [1]])

# Augment with column of ones for theta_0
n = X.shape[0]
X_aug = np.hstack([X, np.ones((n, 1))])

print(mse(X_aug,Y))
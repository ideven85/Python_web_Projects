"""
To use:
1. (For staff) Make sure this file is in the homework/hw02/_STATIC_/ folder

3. Under each function to test, create a new cell with the function corresponding
   to the function you want to test, and pass in your implementation
   as an argument to that function. For example, to test your rv() function:

       TestRowVector(rv)

"""
import numpy as np

import pytest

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


### Testing code

def test_case(inputs, expected, fn=None):
    '''
    Runs a single test case.
    '''
    result = inputs[0]
    if fn:
        result = fn(*inputs)

    shape_error = False
    try:
        ok = np.allclose(result, expected, atol=1e-3)
        if ok:
            if isinstance(expected, np.ndarray):
                assert isinstance(result, np.ndarray) and expected.shape == result.shape
            print('Test case passed!')
            print('----------------------------')
            return True
    except Exception:
        shape_error = True

    # display single inputs in a nicer way
    if len(inputs) == 1:
        inputs = inputs[0]

    if not fn:
        #don't show function inputs if not testing a function
        print('FAILED')
    else:
        print('FAILED on inputs:\n', inputs)

    print('Expected:\n', expected)
    print('Got:\n', result)

    if shape_error:
        print('Hint: Check the shapes of your output.')
    print('----------------------------')
    return False


def RunTestSuite(cases, fn=None, seed=None):
    '''
    Cases is a list of lists (or other 2D iterable) where:
        * each row is a list/tuple/iterable, representing a test case
        * last element of each row is the expected answer
        * all elements before are the inputs to the function to check, in order
        * if the last element (expected answer) is a np array object, the
          student's answer will also be checked for getting shape correct.

    fn is the function to check. if fn=None, only the first element of Cases
       will be checked to see if it is np.allclose() to the last element.
    '''
    passed = 0
    failed = 0
    for entries in cases:
        if seed is not None:
            np.random.seed(seed)
        expected = entries[-1]
        input = entries[:-1]
        if test_case(input, expected, fn):
            passed += 1
        else:
            failed += 1
    if passed == len(cases):
        print('\nAll tests passed!')
    else:
        print('\nRan %d tests: %d passed, %d failed.' % (len(cases), passed, failed))


def lin_reg_analytic(X, Y):
    th = None  # Insert your code here
    return th

def test_lin_reg_analytic(fn):
    '''
    Test function for the analytic solution for linear regression

    First complete lin_reg_analytic() then pass that function to this one.
    '''
    X = np.array([[1, 2, 3, 4],
                  [1, 1, 1, 1]]).T
    Y = np.array([[1, 2.2, 2.8, 4.1]]).T
    ans = np.array([[0.99],
                    [0.05]])
    cases = [( X, Y, ans )]
    RunTestSuite(cases, fn)


def test_cross_validate(fn):
    '''
    Test function for cross_validate()
    '''
    X = np.array([[4, 6, 8, 2, 9, 10, 11, 17],
                  [1, 1, 6, 0, 5, 8, 7, 9],
                  [2, 2, 2, 6, 7, 4, 9, 8],
                  [1, 2, 3, 4, 5, 6, 7, 8]]).T
    Y = np.array([[1, 3, 3, 4, 7, 6, 7, 7]]).T
    n_splits = 3
    lam = 0.1
    ans = 2.5240604037134156
    cases = [( X, Y, n_splits, lam, ridge_analytic, mse, ans )]
    RunTestSuite(cases, fn)


def test_cross_validate_errors(errors):
    '''
    Test function to get cross_validate errors with 3 splits

    First run the following:

        X = np.array([[4, 6, 8, 2, 9, 10, 11, 17],
                      [1, 1, 6, 0, 5, 8, 7, 9],
                      [2, 2, 2, 6, 7, 4, 9, 8],
                      [1, 2, 3, 4, 5, 6, 7, 8]]).T
        Y = np.array([[1, 3, 3, 4, 7, 6, 7, 7]]).T
        lams = [0.2, 0.3]
        errors = None  # Replace with your code
    
    Then pass `errors` to this function
    '''
    try:
        assert np.allclose(errors, [2.0048230032987404, 1.8376243528041645])
        print('Test case passed!')
        print('----------------------------')
        print('All tests passed!')
    except:
        print('FAILED')

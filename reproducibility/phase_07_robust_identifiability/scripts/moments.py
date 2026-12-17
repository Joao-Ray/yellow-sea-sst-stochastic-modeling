"""Deterministic bounds for the frozen Phase 7 ambiguity model."""

import numpy as np


def tie_risk(threshold, bias, variance):
    """Sharp supremum P(|X| > threshold) with |E X|<=bias and Var X<=variance."""
    if min(threshold, bias, variance) < 0 or threshold <= bias:
        raise ValueError("Require threshold > bias >= 0 and variance >= 0")
    if variance >= bias * (threshold - bias):
        second = variance + bias**2
        return 1.0 if threshold**2 <= second else second / threshold**2
    return variance / (variance + (threshold - bias)**2)


def decision_threshold(alpha, bias, variance):
    """Least symmetric threshold for uniform wrong-sign control under moment caps."""
    if not 0 < alpha < 1 or min(bias, variance) < 0:
        raise ValueError("Invalid moment or risk cap")
    if variance == 0:
        return float(bias)
    second_moment_cutoff = np.sqrt((variance + bias**2) / alpha)
    if variance >= bias * (second_moment_cutoff - bias):
        return float(second_moment_cutoff)
    return float(bias + np.sqrt(variance * (1-alpha) / alpha))


def guaranteed_correct(effect, threshold, bias, variance):
    """Sharp lower correct-declaration bound for a specified nonzero true effect."""
    separation = abs(effect) - bias - threshold
    if separation <= 0:
        return 0.0
    return separation**2 / (variance + separation**2)


def coupling_interval(platform_prob, year_prob, loss_table):
    """Sharp expectation interval over all two-by-two couplings of fixed margins."""
    if not (0 <= platform_prob <= 1 and 0 <= year_prob <= 1):
        raise ValueError("Margins must lie in [0, 1]")
    m00, m01, m10, m11 = np.asarray(loss_table, dtype=float).reshape(4)
    gamma = m11 - m10 - m01 + m00
    additive = m00 + (m10-m00)*platform_prob + (m01-m00)*year_prob
    lo = max(0.0, platform_prob+year_prob-1.0)
    hi = min(platform_prob, year_prob)
    a, b = sorted((additive+lo*gamma, additive+hi*gamma))
    return a, b, gamma


def missing_field_bounds(observed, weights, lower, upper):
    """Sharp linear contrast over independent box restrictions on missing cells."""
    observed, weights, lower, upper = np.broadcast_arrays(observed, weights, lower, upper)
    if np.any(lower > upper) or not np.isfinite([weights, lower, upper]).all():
        raise ValueError("Need finite ordered physical cell limits")
    known = np.isfinite(observed)
    center = np.sum(weights[known]*observed[known])
    l = weights[~known]*lower[~known]
    u = weights[~known]*upper[~known]
    return center + np.minimum(l, u).sum(), center + np.maximum(l, u).sum()

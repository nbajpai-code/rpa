"""Tests for RPA & IDP automation ROI calculator."""

from __future__ import annotations

import pytest

from rpakit.roi import ProcessMetrics, calculate_rpa_roi


def test_default_invoice_rpa_roi_positive() -> None:
    res = calculate_rpa_roi()
    assert res["recommended"] is True
    assert res["fte_equivalent_reclaimed"] > 5.0
    assert res["payback_months"] is not None and res["payback_months"] < 6.0


def test_invalid_stp_rate_rejected() -> None:
    with pytest.raises(ValueError):
        calculate_rpa_roi(ProcessMetrics(stp_rate_pct=150.0))

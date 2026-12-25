"""Zero-dependency RPA & Intelligent Document Processing (IDP) ROI Calculator.

Models straight-through processing (STP) rate, FTE hours reclaimed, annual net
savings after bot licensing & maintenance, and payback period in months.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict


@dataclass(frozen=True)
class ProcessMetrics:
    process_name: str = "Invoice_AP_Reconciliation"
    monthly_transactions: int = 12_000
    manual_minutes_per_tx: float = 6.0
    hourly_labor_cost_usd: float = 42.0
    stp_rate_pct: float = 88.0
    implementation_cost_usd: float = 45_000.0
    annual_bot_license_and_ops_usd: float = 18_000.0


def calculate_rpa_roi(cfg: ProcessMetrics = ProcessMetrics()) -> Dict[str, Any]:
    """Compute annual FTE savings, net ROI, and payback months for an RPA bot."""
    if cfg.monthly_transactions < 1 or cfg.manual_minutes_per_tx <= 0:
        raise ValueError("monthly_transactions and manual_minutes_per_tx must be positive")
    if not (0.0 < cfg.stp_rate_pct <= 100.0):
        raise ValueError("stp_rate_pct must be in (0, 100]")

    annual_tx = cfg.monthly_transactions * 12
    automated_tx = annual_tx * (cfg.stp_rate_pct / 100.0)
    hours_saved_yr = (automated_tx * cfg.manual_minutes_per_tx) / 60.0
    fte_equivalent = hours_saved_yr / 2080.0
    gross_savings_yr = hours_saved_yr * cfg.hourly_labor_cost_usd
    net_annual_benefit = gross_savings_yr - cfg.annual_bot_license_and_ops_usd
    payback_months = (
        round((cfg.implementation_cost_usd / net_annual_benefit) * 12.0, 2)
        if net_annual_benefit > 0
        else None
    )
    year1_roi_pct = round(
        ((net_annual_benefit - cfg.implementation_cost_usd) / max(cfg.implementation_cost_usd, 1.0)) * 100.0,
        2,
    )

    return {
        "process": asdict(cfg),
        "annual_hours_saved": round(hours_saved_yr, 2),
        "fte_equivalent_reclaimed": round(fte_equivalent, 2),
        "gross_annual_savings_usd": round(gross_savings_yr, 2),
        "net_annual_benefit_usd": round(net_annual_benefit, 2),
        "payback_months": payback_months,
        "year1_roi_percent": year1_roi_pct,
        "recommended": net_annual_benefit > 0 and (payback_months is not None and payback_months <= 18.0),
    }

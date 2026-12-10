from dataclasses import dataclass
from decimal import Decimal

@dataclass (frozen=True)
class FinancialVariables:
    trm: float
    eth_output_mbps: float
    oym: float
    poles: float
    ducts: float
    call_center: float
    call_center_ws : Decimal
    distribution: float
    collection: float
    web_capex: float
    margin_factor: float
    gmf: float
    fontic: float
    ica: float
    cartera: float
    cartera_ws: Decimal
    monthly_wacc: float
    wacc: float
    min_vpn : float
    min_margin : float
    max_payback : float

    unforeseen_capex : Decimal
    operational_risk : Decimal

    com12_age : Decimal
    com18_age : Decimal
    com24_age : Decimal
    com36_age : Decimal

    com12_dir : Decimal
    com18_dir : Decimal
    com24_dir : Decimal
    com36_dir : Decimal
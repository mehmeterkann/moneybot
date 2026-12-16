from decimal import Decimal

def risk_based_notional(equity:Decimal,risk_pct:Decimal,stop_pct:Decimal,max_notional:Decimal)->Decimal:
    if stop_pct <=0:
        raise ValueError("stop_pct must be greater than 0!")
    return min(equity*risk_pct/stop_pct,max_notional)


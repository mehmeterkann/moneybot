from decimal import Decimal


def slipped_price(price:Decimal,side:str,bps:Decimal)->Decimal:
    k = bps/Decimal(10_000)
    return price * (k+1) if side == "BUY" else price *(1-k)
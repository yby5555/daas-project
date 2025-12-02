import random

def _to_float_or_none(v):
    try:
        if v is None or v == "":
            return None
        return float(v)
    except Exception:
        return None

def _fill_missing_prices(high, low, avg):
    """
    根据已有的价格填充缺失的高/低价
    """
    h = high
    l = low
    a = avg
    
    if (h is None) and (l is not None) and (a is not None):
        if 2 * a - l >= 0:
            h = 2 * a - l
        else:
            h = l + a
    
    if (l is None) and (h is not None) and (a is not None):
        if 2 * a - h >= 0:
            l = 2 * a - h
        else:
            l = h - 2 * a
    
    if (l is None) and (h is None) and (a is not None):
        # 随机浮动
        h = a * (1 + random.uniform(0, 0.3))
        l = a * (1 - random.uniform(0, 0.35))
        
    return (round(h, 2) if h is not None else None), (round(l, 2) if l is not None else None)

def calculate_risk(balance, risk_percent, stop_distance, value_per_price_unit_per_lot):
    risk_cash = float(balance) * float(risk_percent) / 100.0
    denominator = float(stop_distance) * float(value_per_price_unit_per_lot)
    lot = risk_cash / denominator if denominator > 0 else 0.0
    return {"risk_cash": risk_cash, "lot": lot}

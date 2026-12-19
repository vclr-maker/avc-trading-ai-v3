from risk import calculate_risk

def test_risk_budget():
    result = calculate_risk(840, 0.25, 5, 100)
    assert round(result["risk_cash"], 2) == 2.10
    assert round(result["lot"], 4) == 0.0042

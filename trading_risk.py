"""Trading Risk and Position Size Calculator module."""

def calculate_risk(account_balance, stop_loss_price, entry_price):
    if entry_price <= 0:
        raise ValueError("Entry price must be greater than zero.")
    return abs(entry_price - stop_loss_price)

def calculate_position_size(account_balance, risk_percentage, entry_price, stop_loss_price):
    risk_amount = account_balance * risk_percentage
    risk_per_unit = abs(entry_price - stop_loss_price)
    if risk_per_unit == 0:
        return 0.0
    return risk_amount / risk_per_unit

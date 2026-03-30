def apply_rules(total_amount, total_quantity):
    """
    Total > 1000 => 10% discount
    Quantity > 3 => extra 5% discount
    Returns the discounted amount.
    """
    discount_ratio = 0.0
    
    if total_amount > 1000:
        discount_ratio += 0.10
        
    if total_quantity > 3:
        discount_ratio += 0.05
        
    discount = float(total_amount) * discount_ratio
    return float(total_amount) - discount

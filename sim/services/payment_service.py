import random
from sim.engines.failure_engine import should_fail_payment

def simulate_payment(amount, user_id):
    """
    Simulate payment gateway behavior.
    """
    if should_fail_payment():
        return False
    
    # 5% chance of random network failure
    if random.random() < 0.05:
        return False
        
    return True

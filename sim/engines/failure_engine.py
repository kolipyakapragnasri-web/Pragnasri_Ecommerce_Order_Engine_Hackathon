import os

FAILURE_FLAG_FILE = "payment_failure.flag"

def toggle_payment_failure():
    """Toggles persistent payment failure."""
    if os.path.exists(FAILURE_FLAG_FILE):
        os.remove(FAILURE_FLAG_FILE)
        return False
    else:
        with open(FAILURE_FLAG_FILE, 'w') as f:
            f.write("1")
        return True

def should_fail_payment():
    return os.path.exists(FAILURE_FLAG_FILE)

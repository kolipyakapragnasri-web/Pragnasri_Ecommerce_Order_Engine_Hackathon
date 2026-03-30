from django.db import transaction

def atomic_transaction(func):
    """
    Decorator for wrapping functions in a Django atomic transaction.
    If an exception is raised, all DB changes in the block are rolled back.
    """
    def wrapper(*args, **kwargs):
        with transaction.atomic():
            return func(*args, **kwargs)
    return wrapper

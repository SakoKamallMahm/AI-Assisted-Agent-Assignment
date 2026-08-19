from functools import wraps
import time, logging

logger = logging.getLogger(__name__)

def log_async_call(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        logger.info("calling %s", func.__name__)
        start = time.perf_counter()

        result = await func(*args, **kwargs)

        duration = time.perf_counter() - start
        logger.info("done %s in %.2fs", func.__name__, duration)
        return result

    return wrapper

# NOTE: The key idea behind decorators is this:
#        @decorator
#        def my_function():
#        ...
#        just means:
#        my_function = decorator(my_function)
#        and this:
#        @decorator("some config")
#        def my_function():
#        ...
#        Which means:
#        my_function = decorator("some config")(my_function)
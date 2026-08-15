from functools import wraps
import asyncio
import time

def log_async_call(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        start = time.perf_counter()

        result = await func(*args, **kwargs)

        end = time.perf_counter()
        print(f"done {func.__name__} in {end - start:.2f}s")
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
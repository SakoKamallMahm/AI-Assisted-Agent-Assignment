import json


class ServiceUnavailableError(Exception):
    pass


class MalformedResponseError(Exception):
    pass


def fake_api_call(mode):
    if mode == "network":
        raise ConnectionError("could not connect")

    if mode == "bad_json":
        return "{not valid json"

    return '{"agent_role": "Sales", "description": "check sales"}'


def extract_intent(mode):
    try:
        raw = fake_api_call(mode)

    except ConnectionError as e:
        raise ServiceUnavailableError("Intent service unavailable") from e

    try:
        return json.loads(raw)

    except json.JSONDecodeError as e:
        raise MalformedResponseError("Intent service returned invalid JSON") from e


for mode in ["ok", "network", "bad_json"]:
    try:
        result = extract_intent(mode)
        print(mode, result)

    except ServiceUnavailableError as e:
        print(mode, "service problem:", e)

    except MalformedResponseError as e:
        print(mode, "bad response:", e)
        
# NOTE: ChatGPT added custom exceptions for better understanding
#       When working with exceptions make sure you handle the more specific
#       errors first then the broader/more general errors at last

# NOTE: What is a custom exception?
# class InventoryUnavailableError(Exception):
#    pass
# you rasie it:
# raise InventoryUnavailableError("Inventory system is offline")
# or you catch it:
# try:
#     check_inventory()
# except InventoryUnavailableError:
#     print("Could not check inventory right now")

# Custom exceptions help you name failures in your own application language.

# Why Wrap Lower-Level Errors?
# In extract_intent(), we changed this:
# except (APIConnectionError, APITimeoutError) as e:
#     raise IntentServiceUnavailableError(
#         "Could not reach the intent extraction service"
#     ) from e

# The original error is from Groq: APIConnectionError and APITimeoutError
# but the rest of your ap does not need to know Groq's exact internal error names
# your app only needs to know intent extraction service is unavailable so we
# translate the low level error into a project level error

# NOTE: What Does raise ... from e Mean?
# Raise my custom error, but remember the original error that caused it.

# NOTE: try / except / else / finally
# Python exception handling has four parts
# try to do x, except some error and handle it, else run if there is not error, and 
# finally clean up the code and always run this part

# try: code that might fail
# except: handle failure
# else: code that should run only if no exception happened
# finally: cleanup code that must always run

# NOTE: Exception Handling Versus Context Managers
# Context manager guarantees clean up but exception handling decides what to do
# when something fails:
# try:
#     with Session(engine) as session:
#         task = session.get(Task, task_id)
#         task.status = "complete"
#         session.commit()

# except AttributeError:
#     print("Task was not found")

# except Exception:
#     print("Unexpected database error")

# Here the session still closes because of with and the error is still
# handled because of try/except

# expected output:
# ok {'agent_role': 'Sales', 'description': 'check sales'}
# network service problem: Intent service unavailable
# bad_json bad response: Intent service returned invalid JSON
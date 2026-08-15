from contextlib import contextmanager

@contextmanager
def open_resource():
    print("opening")

    try:
        yield "resource value"
    finally:
        print("closing")


with open_resource() as resource:
    print(f"using {resource}")
    raise RuntimeError("forced failure")

# A more realistic example:

from contextlib import contextmanager

@contextmanager
def fake_session():
    print("opening database session")
    session = []

    try:
        yield session
        print("committing changes")
    except Exception:
        print("rolling back changes")
        raise
    finally:
        print("closing database session")


with fake_session() as session:
    session.append("new task")
    print(session)

# output:
# opening database session
# ['new task']
# committing changes
# closing database session
    
# now force an error:

with fake_session() as session:
    session.append("new task")
    raise RuntimeError("database error")

# output:
# opening database session
# rolling back changes
# closing database session
# Traceback ...
# RuntimeError: database error

# NOTE: Context managers such as "with"
#       With is used to open a session, use it and make sure it gets closed afterwards
#       even if something crashes inside
# GENERAL SHAPE:
# with something() as value:
#     use(value)
# Python roughly treats it like this:
# value = something.__enter__()
# try:
#     use(value)
# finally:
#     soemthing.__exit__()
# the finally part is a cleanup which runs even when an error occurs
# CLASS-BASED CONTEXT MANAGER:
# assume we have something like this:
# class DemoContext:
#     def __enter__(self):
#         print("opening")
#         return self
#     def __exit__(self, exc_type, exc_value, traceback):
#         print("closing")
# to use it:
# with DemoContext() as demo:
#     print("inside")

# and the output will be: opening -> inside -> closing
# __enter__ runs at the start and __exit__ runs at the end
# even when there is an error
# with DemoContext():
#     print("inside")
#     raise ValueError("something failed")

# output will be:
# opening
# inside
# closing
# Traceback ...
# ValueError: something failed

# Notice that closing still prints before the error finishes crashing the program.
# That is the whole point.

# What Are exc_type, exc_value, And traceback?
# in __exit__:
# def __exit__(self, exc_type, exc_value, traceback):

# Python passes information about any exception that happened inside the block.
# If no error happened:

# exc_type = None
# exc_value = None
# traceback = None

# If an error happened:

# exc_type = ValueError
# exc_value = ValueError("something failed")
# traceback = ...

# Can A Context Manager Hide Errors?
# Yes. If __exit__ returns True, Python suppresses the exception.

# class DemoContext:
#     def __enter__(self):
#         print("opening")
#         return self

#     def __exit__(self, exc_type, exc_value, traceback):
#         print("closing")
#         return True


# with DemoContext():
#     raise ValueError("bad input")

# print("program continued")

# output:
# opening
# closing
# program continued

# Usually, you do not want to hide errors.
# So most context managers either return False or return nothing:

# def __exit__(self, exc_type, exc_value, traceback):
#     print("closing")

# Returning nothing means None, which behaves like False.
# ------------------------------------------------------
# Simpler Way: contextlib.contextmanager
# For simple cases, you do not need a class.
# You can write this:

# from contextlib import contextmanager

# @contextmanager
# def demo_context():
#     print("opening")
#     try:
#         yield
#     finally:
#         print("closing")

# to use it:
# with demo_context():
#     print("inside")

# opening
# inside
# closing

# The yield is where the with block runs.
# This part runs before the block:
# print("opening")

# This part always runs after:
# finally:
#     print("closing")

# and to force an error:
# from contextlib import contextmanager

# @contextmanager
# def demo_context():
#     print("opening")
#     try:
#         yield
#     finally:
#         print("closing")


# with demo_context():
#     print("inside")
#     raise RuntimeError("forced failure")

# output:
# opening
# inside
# closing
# Traceback ...
# RuntimeError: forced failure

# Again, closing still happens.

# Using as:

# from contextlib import contextmanager

# @contextmanager
# def fake_database_session():
#     print("opening database session")
#     session = {"connected": True}

#     try:
#         yield session
#     finally:
#         session["connected"] = False
#         print("closing database session")

# with fake_database_session() as session:
#     print(session)

# output:
# opening database session
# {'connected': True}
# closing database session

# The value after yield becomes the variable after as.

# Async Context Managers
# async with httpx.AsyncClient() as client:
#     ...

# instead of 
# __enter__ 
# and 
# __exit__ 
# it uses 
# __aenter__
# __aexit__

# In your project, use context managers for anything that must be cleaned up:
# database sessions
# files
# HTTP clients
# locks
# temporary resources
# connections
# For backend and agent systems, context managers are not just clean syntax. 
# They prevent resource leaks.
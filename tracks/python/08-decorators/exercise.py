import functools
import time
from collections.abc import Callable


def count_calls(func):
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper  # TODO: something important is missing here


# TODO: retry, timed (see lesson.md)

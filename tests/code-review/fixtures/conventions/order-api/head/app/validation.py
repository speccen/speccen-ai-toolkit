from functools import wraps

from app.errors import Invalid


def validated(*required):
    def wrap(fn):
        @wraps(fn)
        def inner(payload):
            missing = [key for key in required if key not in payload]
            if missing:
                raise Invalid(f"missing: {', '.join(missing)}")
            return fn(payload)
        return inner
    return wrap

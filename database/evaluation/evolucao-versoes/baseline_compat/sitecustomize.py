import json

_dumps = json.dumps


def _coerce(obj):
    dump = getattr(obj, "model_dump", None)
    if callable(dump):
        return _coerce(dump())
    if isinstance(obj, dict):
        return {key: _coerce(value) for key, value in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_coerce(value) for value in obj]
    return obj


def dumps(obj, *args, **kwargs):
    return _dumps(_coerce(obj), *args, **kwargs)


json.dumps = dumps

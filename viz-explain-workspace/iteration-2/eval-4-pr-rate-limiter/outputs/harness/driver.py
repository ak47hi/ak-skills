"""Run one version of limiter.py on one example input. Used only by trace_py.py; reads the copies in old/ and new/."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def run(version, limit, window, times):
    path = os.path.join(HERE, version, "limiter.py")
    spec = importlib.util.spec_from_file_location("limiter_" + version, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    clock_values = iter(times)
    rl = mod.RateLimiter(limit=limit, window=window, clock=lambda: next(clock_values))
    return [rl.allow("ana") for _ in times]

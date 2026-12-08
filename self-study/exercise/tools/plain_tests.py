"""Collect and call test_* functions of one test file without pytest.

Usage: python plain_tests.py <tests dir> <file name>  (cwd = a scratch copy root
holding src/ and tests/). Only the fixture tmp_path is supplied; any other
fixture is reported as missing. This imitates pytest's collection only roughly.
"""
import importlib.util
import inspect
import sys
import tempfile
import traceback
from pathlib import Path

tests_dir, name = Path(sys.argv[1]), sys.argv[2]
root = tests_dir.parent
sys.path[:0] = [str(root / "src"), str(tests_dir)]
path = tests_dir / name
try:
    import pytest  # noqa: F401
except ModuleNotFoundError:
    # Minimal stand-in: only pytest.raises, the one helper these tests use.
    import contextlib
    import types

    shim = types.ModuleType("pytest")

    @contextlib.contextmanager
    def raises(exc):
        try:
            yield
        except exc:
            return
        raise AssertionError(f"DID NOT RAISE {exc.__name__}")

    shim.raises = raises
    sys.modules["pytest"] = shim
    print("NOTE pytest is not installed; a stand-in that provides only pytest.raises is used")
spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
mod = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(mod)
except BaseException as e:  # noqa: BLE001
    print(f"IMPORT ERROR {type(e).__name__}: {e}")
    sys.exit(3)
passed = failed = errors = 0
for fname, fn in inspect.getmembers(mod, inspect.isfunction):
    if not fname.startswith("test") or fn.__module__ != mod.__name__:
        continue
    params = list(inspect.signature(fn).parameters)
    kwargs = {}
    missing = [p for p in params if p != "tmp_path"]
    if missing:
        print(f"ERROR {fname}: fixture not found {missing}")
        errors += 1
        continue
    if "tmp_path" in params:
        kwargs["tmp_path"] = Path(tempfile.mkdtemp(dir=root))
    try:
        fn(**kwargs)
        print(f"PASS {fname}")
        passed += 1
    except AssertionError as e:
        print(f"FAIL {fname}: {e}")
        failed += 1
    except BaseException as e:  # noqa: BLE001
        tail = traceback.format_exc().splitlines()[-1]
        print(f"ERROR {fname}: {tail}")
        errors += 1
print(f"SUMMARY passed={passed} failed={failed} errors={errors}")
sys.exit(0 if failed == errors == 0 else 1)

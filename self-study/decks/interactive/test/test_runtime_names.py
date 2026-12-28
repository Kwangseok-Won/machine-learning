"""Exercise the same standalone helper loaded by the browser workers."""

import json
import math as triglab
import unittest
from array import array
from math import sin as wave
from pathlib import Path
from runpy import run_path
from types import ModuleType, SimpleNamespace
from unittest.mock import patch


helper = run_path(str(Path(__file__).resolve().parents[1] / "runtime_names.py"))
runtime_names = helper["runtime_names"]


class RuntimeNamesTest(unittest.TestCase):
    def test_imports_variables_and_function_metadata(self):
        def rotate():
            pass

        rotate.units = "radians"
        namespace = {
            "triglab": triglab,
            "wave": wave,
            "rotate": rotate,
            "message": "private contents",
            "positions": [1, 2],
            "angles": array("d", [0.5]),
            "STEP": 0.25,
        }
        # User files may now shadow stdlib modules. Snapshotting must not import.
        with patch("builtins.__import__", side_effect=AssertionError):
            result = runtime_names(namespace)
        self.assertEqual([k for k in helper if not k.startswith("__")], ["runtime_names"])
        self.assertEqual(result[""]["triglab"], "namespace")
        self.assertEqual(result["triglab"]["cos"], "function")
        self.assertEqual(result[""]["wave"], "function")
        self.assertEqual(result[""]["rotate"], "function")
        self.assertEqual(result["rotate"]["units"], "property")
        self.assertEqual(result[""]["STEP"], "constant")
        self.assertEqual(result["message"]["upper"], "method")
        self.assertEqual(result["positions"]["append"], "method")
        self.assertEqual(result["angles"]["tolist"], "method")
        self.assertNotIn("private contents", json.dumps(result))
        self.assertEqual(json.loads(json.dumps(result)), result)

    def test_callable_instance_properties_and_nested_names(self):
        class Arm:
            def move(self):
                pass

        class Model:
            def __call__(self):
                raise AssertionError

            @classmethod
            def build(cls):
                return cls()

        class Robot(Model):
            def __init__(self):
                self.arm = Arm()
                self._internal = 1
                self.back = self

            @property
            def angle(self):
                raise AssertionError

        result = runtime_names({"robot": Robot(), "Robot": Robot})
        self.assertEqual(result[""]["Robot"], "class")
        self.assertEqual(result[""]["robot"], "variable")
        self.assertEqual(result["Robot"]["build"], "method")
        self.assertEqual(result["robot"]["angle"], "property")
        self.assertEqual(result["robot.arm"]["move"], "method")
        self.assertNotIn("_internal", result["robot"])
        self.assertNotIn("robot.back", result)

    def test_no_user_hooks_or_descriptors_run(self):
        calls = []

        def trap(*args):
            calls.append(True)
            raise AssertionError

        class Descriptor:
            __get__ = trap

        class Meta(type):
            __getattribute__ = __eq__ = __hash__ = trap

        class Example(metaclass=Meta):
            __getattribute__ = __getattr__ = __dir__ = __repr__ = trap
            height = Descriptor()
            angle = property(trap)

        class UnsafeDict:
            __dict__ = property(trap)
            move = trap

        class Library(ModuleType):
            __getattribute__ = __getattr__ = __dir__ = trap

        class Namespace(dict):
            items = __iter__ = __getattribute__ = trap

        example = Example()
        example.arm = SimpleNamespace(length=1)
        library = Library("library")
        library.driver = ModuleType("driver")
        result = runtime_names(Namespace(
            item=example, Example=Example, unsafe=UnsafeDict(), lib=library
        ))
        self.assertEqual(calls, [])
        self.assertEqual(result["item.arm"]["length"], "property")
        self.assertEqual(result["Example"]["height"], "property")
        self.assertEqual(result["unsafe"]["move"], "method")
        self.assertEqual(result["lib"]["driver"], "namespace")

    def test_notebook_history_and_non_identifiers_are_excluded(self):
        namespace = dict.fromkeys([
            "get_ipython", "__builtins__", "__name__", "_", "_1", "_i23", "_ih",
            "_oh", "In", "Out", "open", "exit", "quit", "not.a.name", "for", 1,
        ])
        namespace["_velocity"] = 0
        namespace["\uac01\ub3c4"] = 1
        self.assertEqual(set(runtime_names(namespace)[""]), {"_velocity", "\uac01\ub3c4"})
        self.assertEqual(runtime_names(None), {"": {}})

    def test_large_inputs_are_bounded(self):
        library = ModuleType("library")
        vars(library).update({f"member{i}": i for i in range(5000)})
        namespace = {f"name{i}": library for i in range(3000)}
        result = runtime_names(namespace)
        self.assertIn("name2999", result)
        self.assertLessEqual(len(result), 65)
        self.assertLessEqual(sum(map(len, result.values())), 2048)
        self.assertNotIn("library", result[""])

    def test_numpy_when_installed(self):
        try:
            import numpy as np
            from numpy import linalg
        except ImportError:
            self.skipTest("NumPy is optional for the standalone worker tests")
        result = runtime_names({"np": np, "solver": linalg, "x": np.zeros(3)})
        self.assertEqual(result["np"]["array"], "function")
        self.assertEqual(result["np"]["linalg"], "namespace")
        self.assertEqual(result["np.linalg"]["inv"], "function")
        self.assertEqual(result["solver"]["solve"], "function")
        self.assertEqual(result["x"]["shape"], "property")
        self.assertEqual(result["x"]["reshape"], "method")
        self.assertNotIn("np.ndarray", result)


if __name__ == "__main__":
    unittest.main()

"""Collect completion labels after a Pyodide run without evaluating expressions."""


def _make_runtime_names():
    # Resolve dependencies at worker startup, before exercise files enter sys.path.
    from itertools import islice
    from keyword import iskeyword
    from types import (
        BuiltinFunctionType,
        ClassMethodDescriptorType,
        FunctionType,
        GetSetDescriptorType,
        MemberDescriptorType,
        MethodDescriptorType,
        MethodType,
        ModuleType,
    )

    # Bypass even a metaclass's custom __dict__ and __mro__. Ordinary attribute
    # lookup, including dir(), could run user code during completion.
    bases = type.__dict__["__mro__"].__get__
    class_dict = type.__dict__["__dict__"].__get__
    module_dict = ModuleType.__dict__["__dict__"].__get__
    hidden = {
        "_", "_i", "_ii", "_iii", "_ih", "_oh", "_dh", "_exit_code",
        "In", "Out", "get_ipython", "exit", "quit", "open",
    }

    def identifier(name):
        return type(name) is str and len(name) <= 80 and name.isidentifier() and not iskeyword(name)

    def history(name):
        return (
            name in hidden
            or (name.startswith("_") and name[1:].isdigit())
            or (name.startswith("_i") and name[2:].isdigit())
        )

    def kind(name, value, origin):
        cls = type(value)
        if issubclass(cls, ModuleType):
            return "namespace"
        if issubclass(cls, type):
            return "class"
        if cls is MethodType or cls is staticmethod or cls is classmethod:
            return "method"
        if cls is MethodDescriptorType or cls is ClassMethodDescriptorType:
            return "method"
        if cls is FunctionType or cls is BuiltinFunctionType or (origin == "module" and callable(value)):
            return "method" if origin == "class" else "function"
        if cls is property or cls is MemberDescriptorType or cls is GetSetDescriptorType:
            return "property"
        if name.isupper():
            return "constant"
        return "property" if origin in ("class", "instance") else "variable"

    def members(value, category):
        if category == "namespace":
            for name, item in dict.items(module_dict(value)):
                yield name, item, "module"
            return

        lineage = bases(value if category == "class" else type(value))[:16]
        if category != "class":
            for base in lineage:
                field = class_dict(base).get("__dict__")
                # Only use the native instance dictionary descriptor. In
                # particular, do not invoke a property named __dict__.
                if type(field) is not GetSetDescriptorType and type(field) is not MemberDescriptorType:
                    continue
                if field.__objclass__ is base and field.__name__ == "__dict__":
                    for name, item in dict.items(field.__get__(value)):
                        yield name, item, "instance"
                    break
        for base in lineage:
            for name, item in class_dict(base).items():
                yield name, item, "class"

    def runtime_names(namespace):
        """Return a bounded JSON-ready snapshot of identifiers, never their values."""
        result = {"": {}}
        pending = []
        try:
            notebook = any(
                type(key) is str and key == "get_ipython"
                for key in islice(dict.__iter__(namespace), 64)
            )
            # Prioritize recent notebook cells, skipping IPython's history.
            for name, value in islice(reversed(dict.items(namespace)), 2048):
                if not identifier(name) or name.startswith("__") or (notebook and history(name)):
                    continue
                category = result[""][name] = kind(name, value, "root")
                if category != "method" and type(value) is not BuiltinFunctionType:
                    pending.append((name, value, category))
                if len(result[""]) == 256:
                    break
        except (TypeError, RuntimeError):
            pass

        # Visit roots first and at most one extra level of submodules or
        # instance attributes. Never walk all the classes of a library.
        remaining = 2048 - len(result[""])
        for path, value, category in islice(pending, 64):
            if not remaining:
                break
            labels = {}
            try:
                for name, item, origin in islice(members(value, category), 1024):
                    if not identifier(name) or name.startswith("_") or name in labels:
                        continue
                    child = labels[name] = kind(name, item, origin)
                    if "." not in path and item is not value and (
                        child == "namespace" or (origin == "instance" and child == "property")
                    ):
                        pending.append((path + "." + name, item, child))
                    remaining -= 1
                    if not remaining or len(labels) == 640:
                        break
            except Exception:
                # A native object can become unavailable after execution.
                continue
            if labels:
                result[path] = labels
        return result

    return runtime_names


runtime_names = _make_runtime_names()
del _make_runtime_names

"""L018 checker: __init__.py must be empty (no re-exports).

Runs only on a file whose basename is __init__.py; any other path yields no
violations. An empty or docstring-only __init__ is fine. Any real body statement
(import, assignment, def, class, ...) is a re-export and a violation -- one per
offending statement.

Exempt: the A003 registry seam -- a module that defines a module-level dict named
MODELS and a get_model function. That single sanctioned pattern (e.g.
composition_model) may expose its dispatch table from __init__; nothing else may.
"""
import ast

from violation import Violation

_LAW = "L018"
_INIT = "__init__.py"


def _basename(path: str) -> str:
    return path.replace("\\", "/").rsplit("/", 1)[-1]


def _is_docstring(node: ast.stmt) -> bool:
    return (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str))


def _assigns_models(node: ast.stmt) -> bool:
    targets = node.targets if isinstance(node, ast.Assign) else []
    named = [t.id for t in targets if isinstance(t, ast.Name)]
    ann = node.target if isinstance(node, ast.AnnAssign) else None
    if isinstance(ann, ast.Name):
        named.append(ann.id)
    return "MODELS" in named


def _defines_get_model(node: ast.stmt) -> bool:
    fns = (ast.FunctionDef, ast.AsyncFunctionDef)
    return isinstance(node, fns) and node.name == "get_model"


def _is_registry_seam(body: list[ast.stmt]) -> bool:
    has_models = any(_assigns_models(node) for node in body)
    has_getter = any(_defines_get_model(node) for node in body)
    return has_models and has_getter


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation per re-export statement in a non-trivial __init__.py."""
    if _basename(path=path) != _INIT:
        return []
    tree = ast.parse(source, filename=path)
    body = [node for node in tree.body if not _is_docstring(node)]
    if not body or _is_registry_seam(body=body):
        return []
    return [Violation(
        law=_LAW, path=path, line=node.lineno,
        message="__init__.py must be empty (L018); no re-exports outside the A003 registry seam",
    ) for node in body]

"""AST architecture-layer, zero-shim, and import-boundary CI gate (W1-PR4).

Enforces the QuantFlow 6-layer unidirectional dependency DAG plus operational
boundaries across EVERY Python file under ``quantflow/`` (both top-level and
lazy function/method-body imports; skips ``if TYPE_CHECKING:`` blocks only):

- L0: ``common``, ``config``
- L1: ``data``
- L2: ``indicators``
- L3: ``strategy`` (ZERO upward imports into L4/L5/L6/L7/L8)
- L4: ``signal``
- L5: ``execution``, ``reconciliation``
- L6: ``monitoring`` (ONLY package permitted to import ``prometheus_client``)
- L7: ``trading`` (orchestrator & paper-replay harness)
- L8: ``web``, ``cli``

Also guarantees:
- ZERO ``scripts.*`` imports anywhere under ``quantflow/``.
- ZERO ``prometheus_client`` imports outside ``quantflow/monitoring/`` (notably L1 ``data/dq_monitor.py``).
- ZERO legacy upward-import shims left behind (``strategy/engine.py``, ``strategy/research/paper_replay.py``, ``strategy/research/elliott_paper_replay_smoke.py``, ``signal/wave_signal_generator.py``).
"""

from __future__ import annotations

import ast
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
QUANTFLOW_ROOT = REPO_ROOT / "quantflow"

LAYER_RANK: dict[str, int] = {
    "common": 0,
    "config": 0,
    "data": 1,
    "indicators": 2,
    "strategy": 3,
    "signal": 4,
    "execution": 5,
    "reconciliation": 5,
    "monitoring": 6,
    "trading": 7,
    "web": 8,
    "cli": 8,
}

RETIRED_SHIM_PATHS: tuple[str, ...] = (
    "quantflow/strategy/engine.py",
    "quantflow/strategy/research/paper_replay.py",
    "quantflow/strategy/research/elliott_paper_replay_smoke.py",
    "quantflow/strategy/research/elliott_paper_replay_contract.py",
    "quantflow/strategy/research/elliott_cost_grid_contract.py",
    "quantflow/strategy/validation/elliott_cost_package.py",
    "quantflow/signal/wave_signal_generator.py",
)

ALLOWED_DYNAMIC_IMPORTS: frozenset[tuple[str, int]] = frozenset(
    {
        ("quantflow/common/jsonable.py", 85),
    }
)


def _iter_runtime_imports(py_file: Path) -> list[tuple[int, str]]:
    """Return ``(lineno, module_name)`` for all non-TYPE_CHECKING imports."""
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    found: list[tuple[int, str]] = []

    def _is_type_checking_guard(node: ast.If) -> bool:
        test = node.test
        if isinstance(test, ast.Name) and test.id == "TYPE_CHECKING":
            return True
        return (
            isinstance(test, ast.Attribute)
            and test.attr == "TYPE_CHECKING"
            and isinstance(test.value, ast.Name)
        )

    def _walk(node: ast.AST) -> None:
        if isinstance(node, ast.If) and _is_type_checking_guard(node):
            for stmt in node.orelse:
                _walk(stmt)
            return
        if isinstance(node, ast.Import):
            for alias in node.names:
                found.append((node.lineno, alias.name))
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.append((node.lineno, node.module))
        for child in ast.iter_child_nodes(node):
            _walk(child)

    _walk(tree)
    return found


def test_every_quantflow_subpackage_registered_in_layer_rank() -> None:
    """Any new top-level subpackage under quantflow/ must declare its layer rank."""
    unregistered = sorted(
        p.name
        for p in QUANTFLOW_ROOT.iterdir()
        if p.is_dir() and (p / "__init__.py").exists() and p.name not in LAYER_RANK
    )
    assert unregistered == [], f"Unregistered quantflow subpackages: {unregistered}"


def test_no_upward_layer_imports() -> None:
    """Enforce strict unidirectional dependency DAG across all layers (L0..L8)."""
    violations: list[str] = []
    for py_file in sorted(QUANTFLOW_ROOT.rglob("*.py")):
        rel = py_file.relative_to(QUANTFLOW_ROOT)
        if len(rel.parts) < 2:
            continue
        src_pkg = rel.parts[0]
        src_rank = LAYER_RANK[src_pkg]
        for lineno, mod in _iter_runtime_imports(py_file):
            if not mod.startswith("quantflow."):
                continue
            parts = mod.split(".")
            if len(parts) < 2 or parts[1] not in LAYER_RANK:
                continue
            dst_pkg = parts[1]
            dst_rank = LAYER_RANK[dst_pkg]
            if dst_rank > src_rank:
                violations.append(
                    f"{py_file.relative_to(REPO_ROOT).as_posix()}:{lineno} "
                    f"{src_pkg}(L{src_rank}) -> {dst_pkg}(L{dst_rank}) [{mod}]"
                )
    assert violations == [], "Upward layer import violations detected:\n" + "\n".join(violations)


def test_zero_scripts_imports_in_quantflow() -> None:
    """Production package quantflow/ must never import from scripts.*."""
    violations: list[str] = []
    for py_file in sorted(QUANTFLOW_ROOT.rglob("*.py")):
        for lineno, mod in _iter_runtime_imports(py_file):
            if mod == "scripts" or mod.startswith("scripts."):
                violations.append(
                    f"{py_file.relative_to(REPO_ROOT).as_posix()}:{lineno} imports {mod}"
                )
    assert violations == [], "Forbidden scripts.* imports in quantflow/:\n" + "\n".join(violations)


def test_prometheus_client_confined_to_l6_monitoring() -> None:
    """Only L6 quantflow/monitoring/ may import prometheus_client (L1 dq_monitor forbidden)."""
    violations: list[str] = []
    for py_file in sorted(QUANTFLOW_ROOT.rglob("*.py")):
        rel = py_file.relative_to(QUANTFLOW_ROOT)
        src_pkg = rel.parts[0] if len(rel.parts) >= 2 else ""
        if src_pkg == "monitoring":
            continue
        for lineno, mod in _iter_runtime_imports(py_file):
            if mod == "prometheus_client" or mod.startswith("prometheus_client."):
                violations.append(
                    f"{py_file.relative_to(REPO_ROOT).as_posix()}:{lineno} imports {mod}"
                )
    assert violations == [], "prometheus_client imported outside L6 monitoring:\n" + "\n".join(
        violations
    )


def test_zero_legacy_upward_import_shims_exist() -> None:
    """Retired files moved in W1-PR4 must remain deleted (zero temporary shims)."""
    existing = [rel for rel in RETIRED_SHIM_PATHS if (REPO_ROOT / rel).exists()]
    assert existing == [], f"Legacy shim files must not exist: {existing}"


def test_no_unallowlisted_dynamic_imports() -> None:
    """QI-W0: block importlib.import_module and __import__ except jsonable.py:85."""
    violations: list[str] = []
    for py_file in sorted(QUANTFLOW_ROOT.rglob("*.py")):
        rel = py_file.relative_to(REPO_ROOT).as_posix()
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=rel)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func
            is_dyn = (isinstance(fn, ast.Attribute) and fn.attr == "import_module") or (
                isinstance(fn, ast.Name) and fn.id in ("import_module", "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYNAMIC_IMPORTS:
                violations.append(f"{rel}:{node.lineno}")
    assert violations == [], "Unallowlisted dynamic imports detected:\n" + "\n".join(violations)

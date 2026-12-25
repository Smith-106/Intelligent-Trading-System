"""Deterministic Pydantic v2 -> OpenAPI 3.1 -> TypeScript contract exporter (W3-PR2).

Usage:
    python scripts/export_station_openapi.py           # write OpenAPI JSON + TS types
    python scripts/export_station_openapi.py --check   # fail with exit 1 on any drift
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from quantflow.web.schemas import build_station_openapi_schema  # noqa: E402

DEFAULT_OUTPUT_DIR = REPO_ROOT / "frontend" / "src" / "lib" / "generated"
OPENAPI_FILENAME = "station-openapi.json"
TS_FILENAME = "api-types.ts"


def _ts_type_from_schema(schema: dict[str, Any]) -> str:
    """Convert an OpenAPI 3.1 JSON Schema node into a TypeScript type expression."""
    if "$ref" in schema:
        return str(schema["$ref"]).rsplit("/", 1)[-1]

    if "const" in schema:
        return json.dumps(schema["const"])

    if "enum" in schema:
        return " | ".join(json.dumps(v) for v in schema["enum"])

    if "anyOf" in schema:
        parts = [_ts_type_from_schema(sub) for sub in schema["anyOf"]]
        deduped = list(dict.fromkeys(parts))
        return " | ".join(deduped)

    if "oneOf" in schema:
        parts = [_ts_type_from_schema(sub) for sub in schema["oneOf"]]
        deduped = list(dict.fromkeys(parts))
        return " | ".join(deduped)

    schema_type = schema.get("type")
    if isinstance(schema_type, list):
        parts = [_ts_type_from_schema({**schema, "type": t}) for t in schema_type]
        return " | ".join(dict.fromkeys(parts))

    if schema_type == "null":
        return "null"
    if schema_type == "boolean":
        return "boolean"
    if schema_type in ("integer", "number"):
        return "number"
    if schema_type == "string":
        return "string"
    if schema_type == "array":
        prefix_items = schema.get("prefixItems")
        if isinstance(prefix_items, list) and prefix_items:
            tuple_types = ", ".join(_ts_type_from_schema(item) for item in prefix_items)
            return f"[{tuple_types}]"
        items = schema.get("items")
        if isinstance(items, dict):
            item_type = _ts_type_from_schema(items)
            return f"Array<{item_type}>"
        return "Array<unknown>"
    if schema_type == "object":
        addl = schema.get("additionalProperties")
        if isinstance(addl, dict):
            val_type = _ts_type_from_schema(addl)
            return f"Record<string, {val_type}>"
        return "Record<string, unknown>"

    return "unknown"


def render_typescript_types(openapi_doc: dict[str, Any]) -> str:
    """Render deterministic TypeScript interfaces from OpenAPI ``components.schemas``."""
    schemas: dict[str, dict[str, Any]] = openapi_doc.get("components", {}).get("schemas", {})
    lines: list[str] = [
        "/* eslint-disable */",
        "/**",
        " * AUTO-GENERATED FILE — DO NOT EDIT MANUALLY.",
        " * Source of truth: quantflow/web/schemas.py",
        " * Regenerate via: python scripts/export_station_openapi.py",
        " */",
        "",
    ]

    for name in sorted(schemas):
        definition = schemas[name]
        props: dict[str, dict[str, Any]] = definition.get("properties", {})
        required = set(definition.get("required", ()))
        lines.append(f"export interface {name} {{")
        for prop_name, prop_schema in props.items():
            ts_type = _ts_type_from_schema(prop_schema)
            optional = "" if prop_name in required else "?"
            lines.append(f"  {prop_name}{optional}: {ts_type};")
        if definition.get("additionalProperties", False) is True:
            lines.append("  [key: string]: unknown;")
        lines.append("}")
        lines.append("")

    # Stable route catalog for contract verification
    paths: dict[str, Any] = openapi_doc.get("paths", {})
    lines.append("export const STATION_API_PATHS = {")
    for path in sorted(paths):
        methods = sorted(paths[path].keys())
        for method in methods:
            op_id = paths[path][method]["operationId"]
            lines.append(f"  {op_id}: {json.dumps(path)},")
    lines.append("} as const;")
    lines.append("")
    return "\n".join(lines)


def generate_contract_files() -> tuple[str, str]:
    """Return ``(openapi_json_text, typescript_text)`` deterministically."""
    doc = build_station_openapi_schema()
    openapi_text = json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ts_text = render_typescript_types(doc)
    return openapi_text, ts_text


def export_contracts(*, output_dir: Path = DEFAULT_OUTPUT_DIR, check: bool = False) -> int:
    """Write or verify OpenAPI + TypeScript generated contract files."""
    openapi_text, ts_text = generate_contract_files()
    openapi_path = output_dir / OPENAPI_FILENAME
    ts_path = output_dir / TS_FILENAME

    targets = ((openapi_path, openapi_text), (ts_path, ts_text))
    if check:
        drifted: list[str] = []
        for path, expected in targets:
            if not path.exists():
                drifted.append(f"MISSING: {path}")
                continue
            actual = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            if actual != expected:
                drifted.append(f"DRIFT: {path}")
        if drifted:
            for item in drifted:
                print(item, file=sys.stderr)
            print(
                "Run `python scripts/export_station_openapi.py` to synchronize contracts.",
                file=sys.stderr,
            )
            return 1
        print(
            f"Station OpenAPI + TS contracts are in sync ({len(build_station_openapi_schema()['components']['schemas'])} schemas)."
        )
        return 0

    output_dir.mkdir(parents=True, exist_ok=True)
    for path, content in targets:
        path.write_text(content, encoding="utf-8", newline="\n")
    print(f"Exported OpenAPI + TS contracts to {output_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export or verify QuantFlow Station OpenAPI 3.1 + TypeScript contracts."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify generated files match on-disk files; exit 1 on drift.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Target directory for generated contract files.",
    )
    args = parser.parse_args(argv)
    return export_contracts(output_dir=args.output_dir, check=args.check)


if __name__ == "__main__":
    raise SystemExit(main())

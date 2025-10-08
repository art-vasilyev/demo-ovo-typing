import ast
import logging
import subprocess
from pathlib import Path
from typing import Dict

ROOT = Path(__file__).parent

OBJECTS_DIR = ROOT / "objects"

FIELD_TYPE_MAP: Dict[str, str] = {
    "IntegerField": "int",
    "StringField": "str",
    "BooleanField": "bool",
    "FloatField": "float",
}

logger = logging.getLogger(__name__)


def run_stubgen():
    """Run stubgen for the objects."""
    logger.info("Running stubgen")
    subprocess.run(["stubgen", "-o", str(ROOT), str(OBJECTS_DIR)], check=True)


def get_field_type(call: ast.Call) -> str:
    """Convert a field constructor call to a Python type string."""
    if isinstance(call.func, ast.Attribute):
        name = call.func.attr
    elif isinstance(call.func, ast.Name):
        name = call.func.id
    else:
        return "Incomplete"

    py_type = FIELD_TYPE_MAP.get(name, "Incomplete")
    return py_type


def extract_fields_from_class(class_node: ast.ClassDef) -> Dict[str, str]:
    """Return mapping of field_name -> type for a class's 'fields' dict."""
    for stmt in class_node.body:
        if isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name) and t.id == "fields" and isinstance(stmt.value, ast.Dict):
                    return {
                        k.value: get_field_type(v)
                        for k, v in zip(stmt.value.keys, stmt.value.values)
                        if isinstance(k, ast.Constant) and isinstance(v, ast.Call)
                    }
    return {}


def extract_fields_from_file(py_path: Path) -> Dict[str, Dict[str, str]]:
    """Return mapping of class_name -> {field_name: type} for a Python file."""
    tree = ast.parse(py_path.read_text())
    result = {}
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            fields = extract_fields_from_class(node)
            if fields:
                result[node.name] = fields
    return result


def update_stub(pyi_path: Path, annotations: Dict[str, Dict[str, str]]):
    """Insert type annotations into a .pyi file using AST."""
    tree = ast.parse(pyi_path.read_text())

    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name in annotations:
            existing = {t.target.id for t in node.body if isinstance(t, ast.AnnAssign) and isinstance(t.target, ast.Name)}
            for fname, ftype in annotations[node.name].items():
                if fname in existing:
                    continue
                ann_node = ast.parse(ftype, mode="eval").body
                node.body.insert(0, ast.AnnAssign(ast.Name(fname, ast.Store()), ann_node, None, 1))

    pyi_path.write_text(ast.unparse(tree))
    logger.info("Updated stub: %s", pyi_path)


def process_stubs():
    """Process all .pyi files in OBJECTS_DIR and add type annotations for fields."""
    for pyi_path in OBJECTS_DIR.rglob("*.pyi"):
        py_path = pyi_path.with_suffix(".py")
        if not py_path.exists():
            logger.warning("No original .py for %s", pyi_path)
            continue
        annotations = extract_fields_from_file(py_path)
        if annotations:
            update_stub(pyi_path, annotations)


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    run_stubgen()
    process_stubs()


if __name__ == "__main__":
    main()


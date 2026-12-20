"""D-213 test copy only. Dry run by default, --prepare requires an isolated checkout."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def inventory():
    # serve.py blocks on import. Read its two pinned literal tables without running it.
    paths = {"MODULES": "AGENT_OS_3D_YERLESIM", "MODELS": "superagent/09_visualization"}
    result = {}
    source = (ROOT / "office3d/serve.py").read_text(encoding="utf8")
    for node in ast.parse(source).body:
        if not isinstance(node, ast.Assign) or not isinstance(node.targets[0], ast.Name):
            continue
        name = node.targets[0].id
        if name in paths:
            for relative, digest in ast.literal_eval(node.value).items():
                path = Path(relative)
                if path.is_absolute() or path.drive or ".." in path.parts:
                    raise ValueError("Geçersiz envanter yolu")
                result[Path(paths[name]) / path] = digest
    if len(result) != 14:
        raise ValueError("D-205 envanteri eksik")
    return result


INVENTORY = inventory()


def check_path(path):
    for part in (*reversed(path.parents), path):
        if part.name.casefold() == "agent-os-main":
            raise ValueError("Canlı kök kapsam dışında")
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("Yönlendirilmiş yol")
        if part != path and not stat.S_ISDIR(info.st_mode):
            raise ValueError("Geçersiz üst klasör")


def inspect(root):
    records = []
    for relative, expected in INVENTORY.items():
        path = root / relative
        item = {"path": relative.as_posix(), "expected": expected}
        try:
            check_path(path)
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("Normal tekil dosya bekleniyor")
            content = path.read_bytes()
            digest = hashlib.sha256(content).hexdigest()
            item.update(size=len(content), actual=digest, status="ok" if digest == expected else "changed")
        except FileNotFoundError:
            item.update(status="missing")
        except (ValueError, OSError) as error:
            item.update(status="invalid", reason=str(error))
        records.append(item)
    return records


def complete(records):
    return len(records) == 14 and all(item["status"] == "ok" for item in records)


def prepare(destination, sources, copy=False):
    target = inspect(destination)
    report = {"target": target, "sources": [], "created": []}
    if any(item["status"] not in ("ok", "missing") for item in target):
        return dict(report, error="Hedef dosya farklı veya erişilemiyor")
    if complete(target):
        return dict(report, selected="local", verified=target)
    for source in sources:
        records = inspect(source)
        report["sources"].append({"root": str(source), "files": records})
        if complete(records):
            break
    else:
        return dict(report, error="Tek kökte 14/14 doğrulanamadı")
    report["selected"] = str(source)
    if not copy:
        return report

    # Publish complete files only. An interruption during staging leaves the
    # expected name absent. Linking refuses to replace an existing destination.
    created = []
    try:
        for item in target:
            if item["status"] == "ok":
                continue
            relative = Path(item["path"])
            origin, path = source / relative, destination / relative
            check_path(origin)
            data = origin.read_bytes()
            if hashlib.sha256(data).hexdigest() != INVENTORY[relative]:
                raise ValueError(item["path"] + " kaynak değişti")
            check_path(path)
            path.parent.mkdir(parents=True, exist_ok=True)
            check_path(path)
            with tempfile.TemporaryDirectory(dir=path.parent, prefix=".d213-") as folder:
                staged = Path(folder) / "asset"
                staged.write_bytes(data)
                if hashlib.sha256(staged.read_bytes()).hexdigest() != INVENTORY[relative]:
                    raise ValueError(item["path"] + " aktarım başarısız")
                original = staged.stat()
                check_path(path)
                os.link(staged, path)
                created.append((path, original))
            report["created"].append(item["path"])
        report["verified"] = inspect(destination)
        if not complete(report["verified"]):
            raise ValueError("Hedef 14/14 doğrulanamadı")
        return report
    except BaseException:
        for path, original in reversed(created):
            try:
                check_path(path)
                if os.path.samestat(original, path.lstat()):
                    path.unlink()
            except FileNotFoundError:
                continue
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true", help="Prepare this isolated test checkout")
    parser.add_argument("--source", type=Path, help="Read-only isolated D-205 archive root")
    args = parser.parse_args()
    check_path(ROOT)
    if args.prepare:
        branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip()
        if branch != "d-213-office-view-switch":
            parser.error("Yalnız izole d-213-office-view-switch test kopyası")
    archive = args.source or Path.home() / "Projects" / "AGENT-OS-Arsiv"
    archive = Path(os.path.abspath(archive))
    result = prepare(ROOT, [archive, archive / "2026-12-13_2004/temiz"], args.prepare)
    print(json.dumps(result, indent=2))
    return int("error" in result)


if __name__ == "__main__":
    raise SystemExit(main())

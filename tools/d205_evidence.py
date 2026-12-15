"""D-205 evidence. Compare a delivery against the original Git objects, never the worker tree."""
import ast
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = "superagent/03_briefs/D-205_REPORT.md"
SERVER = "office3d/serve.py"
DOC_LINES = [49, 50, 51, 52]


def git(*args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", *args], cwd=ROOT, timeout=10,
        stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
    ).decode("utf-8")


def source_sha():
    sha = git("rev-parse", "--verify", "HEAD^{commit}").strip()
    if not re.fullmatch("[a-f0-9]{40}", sha):
        raise ValueError("source_sha")
    return sha


def blobs_match(sha, delivery):
    if not re.fullmatch("[a-f0-9]{40}", sha):
        return False
    ids = git("rev-parse", sha + ":" + REPORT, sha + ":" + SERVER).splitlines()
    return ids == [delivery.get("report_blob"), delivery.get("server_blob")]


def reference(sha):
    if not re.fullmatch("[a-f0-9]{40}", sha):
        raise ValueError("source_sha")
    report = git("cat-file", "blob", sha + ":" + REPORT).splitlines()
    source = git("cat-file", "blob", sha + ":" + SERVER)
    # The installation script supplies the folder rule. Refuse drift in its evidence.
    anchors = {
        49: r"office3d\serve.py",
        50: r'([^"]+\.(glb|js))',
        51: r"if ($Matches[2] -eq 'glb') { 'superagent\09_visualization' } else { 'AGENT_OS_3D_YERLESIM' }",
        52: "$rel = Join-Path $folder $Matches[1]",
        60: "$files.Count -ne 14",
    }
    for number, fragment in anchors.items():
        if len(report) < number or fragment not in report[number - 1]:
            raise ValueError("document_changed")
    groups = {"MODULES": ("AGENT_OS_3D_YERLESIM", ".js", 3, 47),
              "MODELS": ("superagent/09_visualization", ".glb", 11, 49)}
    result = {}
    for node in ast.parse(source).body:
        if not isinstance(node, ast.Assign) or not isinstance(node.targets[0], ast.Name):
            continue
        name = node.targets[0].id
        if name not in groups:
            continue
        folder, suffix, count, mapping = groups.pop(name)
        if not isinstance(node.value, ast.Dict) or len(node.value.keys) != count:
            raise ValueError("manifest_count")
        if f'ROOT / "{folder}" / name, digest' not in source.splitlines()[mapping - 1]:
            raise ValueError("mapping_changed")
        for key, value in zip(node.value.keys, node.value.values):
            filename = ast.literal_eval(key)
            digest = ast.literal_eval(value)
            if not re.fullmatch(r"[A-Za-z0-9_ ()-]+(?:/[A-Za-z0-9_-]+)*\.(?:js|glb)", filename):
                raise ValueError("manifest_name")
            path = folder + "/" + filename
            if path in result or not filename.endswith(suffix) or not re.fullmatch("[0-9a-f]{64}", digest):
                raise ValueError("manifest_entry")
            result[path] = {"path": path, "source_line": key.lineno, "doc_lines": DOC_LINES.copy()}
    if groups or len(result) != 14:
        raise ValueError("manifest_incomplete")
    return result


def verify(task, sha, delivery):
    if not isinstance(delivery, dict) or delivery.get("task_id") != task or delivery.get("source_sha") != sha:
        return "task_or_sha_mismatch", []
    expected = reference(sha)
    rows = delivery.get("files")
    if not isinstance(rows, list) or len(rows) != len(expected):
        return "file_count", []
    # Never copy arbitrary model text into the office journal.
    checked = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("path"), str):
            return "invalid_row", checked
        want = expected.pop(row["path"], None)
        if want is None:
            return "unknown_or_duplicate_path", checked
        lines = row.get("doc_lines")
        if type(row.get("source_line")) is not int or row["source_line"] != want["source_line"]:
            return "source_line_mismatch", checked
        if lines != want["doc_lines"] or any(type(n) is not int for n in lines):
            return "document_line_mismatch", checked
        checked.append({k: row[k] for k in want})
    return "verified", checked

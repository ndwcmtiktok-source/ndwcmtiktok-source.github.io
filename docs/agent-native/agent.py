"""Offline agent navigation; no installs, network, model calls, or source edits."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = Path(__file__).with_name("manifest.json")
SUFFIXES = {".py", ".js", ".ts", ".tsx", ".jsx", ".cjs", ".mjs", ".css", ".html", ".md", ".toml", ".yml", ".yaml", ".ps1", ".sh", ".sql", ".json", ".txt"}
DENY = {".git", ".venv", "node_modules", "clients", "customer", "customers", "secrets", "credentials", "logs", "out", "output", "artifacts", "runtime", "data", "calibration", "private", "backups", "vaults", "cache", "__pycache__"}
SECRET_NAME = re.compile(r"(^|[._-])(secret[s]?|credential[s]?|password[s]?|token[s]?|api[_-]?key[s]?)([._-]|$)", re.I)


def safe_path(value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        return False
    p = PurePosixPath(value)
    return not p.is_absolute() and value == p.as_posix() and all(x not in {".", ".."} for x in p.parts) and value != "."


def under(path, prefix):
    return path == prefix or path.startswith(prefix + "/")


def visible(path, roots):
    if not safe_path(path) or not any(under(path, x) for x in roots):
        return False
    p = PurePosixPath(path)
    if any(x.lower() in DENY or x.lower().startswith(".env") or SECRET_NAME.search(x) for x in p.parts):
        return False
    return p.suffix.lower() in SUFFIXES


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30).stdout


def validate(manifest, tracked):
    if manifest.get("schema") != "ndwcm.agent-native/1":
        raise ValueError("unsupported manifest schema")
    for key in ("navigation_roots", "required_paths"):
        values = manifest.get(key)
        if not isinstance(values, list) or not values or not all(safe_path(x) for x in values) or len(set(values)) != len(values):
            raise ValueError("invalid or duplicate paths: " + key)
    missing = sorted(set(manifest["required_paths"]) - tracked)
    if missing:
        raise ValueError("required tracked paths missing: " + ", ".join(missing))
    if any(not any(under(p, root) for p in tracked) for root in manifest["navigation_roots"]):
        raise ValueError("navigation root no longer tracked; refresh manifest")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["doctor", "map", "verify", "self-test"])
    parser.add_argument("--prefix", default=None, help="Limit map to a relative path")
    parser.add_argument("--limit", type=int, default=80, help="Maximum map entries, 1–500")
    args = parser.parse_args()
    if args.command == "self-test":
        assert visible("src/main.py", ["src"])
        assert not visible("src/../main.py", ["src"])
        assert not visible("src/.env.example", ["src"])
        assert not visible("src/api-key.json", ["src"])
        assert not visible("src/clients/a.json", ["src"])
        assert not visible("src2/main.py", ["src"])
        assert not visible("src/photo.png", ["src"])
        sample = {"schema": "ndwcm.agent-native/1", "navigation_roots": ["src"], "required_paths": ["src/main.py"]}
        validate(sample, {"src/main.py"})
        try:
            validate(sample, {"src/other.py"})
        except ValueError:
            pass
        else:
            raise AssertionError("missing reference was accepted")
        print("agent-native self-test: PASS (synthetic; no project tests)")
        return 0
    if args.prefix is not None and not safe_path(args.prefix):
        parser.error("prefix must be a normalized repository-relative path")
    if not 1 <= args.limit <= 500:
        parser.error("limit must be 1–500")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if Path(git("rev-parse", "--show-toplevel").decode("utf-8").strip()).resolve() != ROOT:
        raise ValueError("script is not in the expected Git root")
    tracked = {p.decode("utf-8", errors="surrogateescape") for p in git("ls-files", "-z", "--cached").split(b"\0") if p}
    validate(manifest, tracked)
    if args.command == "map":
        paths = sorted(p for p in tracked if visible(p, manifest["navigation_roots"]) and (args.prefix is None or under(p, args.prefix)))
        print(json.dumps({"paths": paths[:args.limit], "total_matches": len(paths), "truncated": len(paths) > args.limit}, indent=2))
    elif args.command == "doctor":
        print(json.dumps({"repository": manifest["repository"], "python": sys.version.split()[0], "git": git("--version").decode("utf-8").strip(), "head": git("rev-parse", "HEAD").decode("ascii").strip(), "manifest": "valid", "tracked_files": len(tracked)}, indent=2))
    else:
        print("agent-native manifest: PASS (tracked paths only; project tests not run)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print("agent-native check failed: " + type(exc).__name__, file=sys.stderr)
        sys.exit(1)

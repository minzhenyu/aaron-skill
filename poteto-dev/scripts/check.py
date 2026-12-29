"""Preview or run reviewed project checks from the repository root."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("--run", nargs="*", metavar="CHECK")
args = parser.parse_args()
try:
    checks = json.loads(Path(".poteto/checks.json").read_text(encoding="utf-8"))
except (OSError, ValueError) as error:
    parser.error(str(error))
if not isinstance(checks, dict) or not checks:
    parser.error("Expected a nonempty map of checks")
for name, cmd in checks.items():
    if not name or not isinstance(cmd, list) or not cmd or not all(
        isinstance(x, str) and x and "\0" not in x for x in cmd
    ):
        parser.error(f"Invalid check {name!r}")
selected = args.run or list(checks)
if set(selected) - checks.keys():
    parser.error("Unknown check")
failed = []
for name in selected:
    print(name, shlex.join(checks[name]), flush=True)
    if args.run is None:
        continue
    try:
        status = subprocess.run(checks[name], timeout=900).returncode
    except (OSError, subprocess.TimeoutExpired) as error:
        print(error)
        status = 1
    print(name, "FAIL" if status else "PASS", status, flush=True)
    if status:
        failed.append(name)
raise SystemExit(int(bool(failed)))

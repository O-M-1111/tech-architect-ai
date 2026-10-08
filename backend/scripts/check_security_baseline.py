"""
Phase 23 baseline scan.

Greps the app/ directory for forbidden patterns (eval, exec, subprocess,
os.system, pickle.loads) and obvious secret literals. Exits non-zero on any
violation so a CI could gate on it.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "app"

FORBIDDEN = [
    ("eval(", "eval is forbidden"),
    ("exec(", "exec is forbidden"),
    ("subprocess.", "subprocess is forbidden in app/"),
    ("os.system(", "os.system is forbidden in app/"),
    ("pickle.loads(", "untrusted pickle is forbidden"),
]

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (RSA|EC|OPENSSH) PRIVATE KEY-----"),
]


def scan_forbidden() -> int:
    violations = 0
    for py in ROOT.rglob("*.py"):
        text = py.read_text(encoding="utf-8")
        for needle, message in FORBIDDEN:
            if needle in text:
                print(f"X {py.relative_to(ROOT.parent)}: {message} (found `{needle}`)")
                violations += 1
    return violations


def scan_secrets() -> int:
    violations = 0
    for py in ROOT.rglob("*.py"):
        text = py.read_text(encoding="utf-8")
        for pat in SECRET_PATTERNS:
            for m in pat.finditer(text):
                line = text[: m.start()].count("\n") + 1
                print(f"X {py.relative_to(ROOT.parent)}:{line}: possible secret literal")
                violations += 1
    return violations


def main() -> int:
    print("== Forbidden patterns ==")
    v1 = scan_forbidden()
    print(f"   {'OK' if v1 == 0 else f'{v1} violation(s)'}")

    print()
    print("== Secret literals ==")
    v2 = scan_secrets()
    print(f"   {'OK' if v2 == 0 else f'{v2} violation(s)'}")

    print()
    if v1 == 0 and v2 == 0:
        print("Security baseline: no forbidden patterns, no secret literals.")
        return 0
    print("Security baseline: violations found. Fix before shipping.")
    return 1


if __name__ == "__main__":
    sys.exit(main())

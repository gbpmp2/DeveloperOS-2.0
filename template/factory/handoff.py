"""Print a filtered copy of the product's current handoff for private review."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def redact(value):
    value = re.sub(
        r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----.*?(?:-----END [A-Z0-9 ]*PRIVATE KEY-----|\Z)",
        "[REDACTED PRIVATE KEY]", value, flags=re.S,
    )
    value = re.sub(r"(?i)([a-z][\w+.-]*://)[^/\s@]+@", r"\1[REDACTED]@", value)
    value = re.sub(
        r"""(?im)(\b(?:[\w-]*token|[\w-]*secret|[\w-]*password|[\w-]*api[_-]?key|authorization)\b["']?[ \t]*[:=][ \t]*).*$""",
        r"\1[REDACTED]", value,
    )
    return re.sub(
        r"(?i)\b(?:bearer[ \t]+[^\s]+|(?:gh[pousr]_|github_pat_|sk-)[\w-]{8,})",
        "[REDACTED]", value,
    )


if __name__ == "__main__":
    for name in ("STATUS.md", "HANDOFF.md"):
        path = ROOT / name
        if path.is_symlink() or not path.is_file():
            raise SystemExit(f"Expected a regular file for {name}")
        print(redact(path.read_text(encoding="utf-8-sig")))

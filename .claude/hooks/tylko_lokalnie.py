#!/usr/bin/env python3
"""PreToolUse dla agentów: blokuje polecenia wychodzące poza lokalny katalog roboczy.
To dodatkowa warstwa (dopasowanie tekstu), nie piaskownica - twarde reguły są po stronie GitHub."""
import json, re, sys

BLOCK = [r"\bgit\b[^|;&]*\bpush\b", r"\bgit\b[^|;&]*\b(remote|tag|config)\b", r"\bgh\b", r"\b(curl|wget|ssh|scp)\b",
         r"\bgit\b[^|;&]*\b(checkout|switch)\s+(-\w+\s+)*main\b", r"\brm\s+-[a-z]*r[a-z]*\s+(/|\.git\b)"]
cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
for pattern in BLOCK:
    if re.search(pattern, cmd):
        print(f"Zablokowane dla agenta (najmniejsze uprawnienia): {pattern}", file=sys.stderr)
        sys.exit(2)

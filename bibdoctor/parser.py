"""Pure-Python BibTeX parser and formatter (zero external dependencies)."""
from __future__ import annotations
from dataclasses import dataclass, field
import re


@dataclass
class BibEntry:
    entry_type: str
    key: str
    fields: dict[str, str] = field(default_factory=dict)
    line_number: int = 1

    def get(self, name: str, default: str = "") -> str:
        return self.fields.get(name.lower(), default)


def _strip_outer_delimiters(val: str) -> str:
    s = val.strip()
    if len(s) >= 2 and ((s[0] == "{" and s[-1] == "}") or (s[0] == '"' and s[-1] == '"')):
        return s[1:-1].strip()
    return s


def parse_bibtex(text: str) -> list[BibEntry]:
    """Parse BibTeX content into a list of BibEntry records, preserving field order."""
    entries: list[BibEntry] = []
    n = len(text)
    i = 0

    while i < n:
        at_idx = text.find("@", i)
        if at_idx == -1:
            break
        line_num = text.count("\n", 0, at_idx) + 1
        brace_idx = text.find("{", at_idx)
        if brace_idx == -1:
            break

        entry_type = text[at_idx + 1 : brace_idx].strip().lower()
        if not entry_type or entry_type in ("comment", "preamble", "string"):
            i = brace_idx + 1
            continue

        # Find matching closing brace for the entry
        depth = 0
        j = brace_idx
        while j < n:
            ch = text[j]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if depth != 0:
            break

        body = text[brace_idx + 1 : j].strip()
        i = j + 1

        comma_idx = body.find(",")
        if comma_idx == -1:
            continue
        key = body[:comma_idx].strip()
        rest = body[comma_idx + 1 :]

        fields = _parse_fields(rest)
        entries.append(BibEntry(entry_type=entry_type, key=key, fields=fields, line_number=line_num))

    return entries


def _parse_fields(raw: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    n = len(raw)
    i = 0

    while i < n:
        # Skip whitespace and commas
        while i < n and raw[i] in " \t\r\n,":
            i += 1
        if i >= n:
            break

        eq = raw.find("=", i)
        if eq == -1:
            break
        name = raw[i:eq].strip().lower()
        i = eq + 1
        while i < n and raw[i] in " \t\r\n":
            i += 1
        if i >= n:
            break

        if raw[i] == "{":
            depth = 0
            start = i
            while i < n:
                if raw[i] == "{":
                    depth += 1
                elif raw[i] == "}":
                    depth -= 1
                    if depth == 0:
                        i += 1
                        break
                i += 1
            val = _strip_outer_delimiters(raw[start:i])
        elif raw[i] == '"':
            start = i
            i += 1
            while i < n:
                if raw[i] == '"' and raw[i - 1] != "\\":
                    i += 1
                    break
                i += 1
            val = _strip_outer_delimiters(raw[start:i])
        else:
            start = i
            while i < n and raw[i] not in ",\r\n}":
                i += 1
            val = raw[start:i].strip()

        val = re.sub(r"\s+", " ", val).strip()
        if name:
            fields[name] = val

    return fields


def format_bibtex(entries: list[BibEntry]) -> str:
    """Format a list of BibEntry objects into clean, consistent BibTeX."""
    blocks: list[str] = []
    for e in entries:
        lines = [f"@{e.entry_type}{{{e.key},"]
        items = list(e.fields.items())
        for idx, (k, v) in enumerate(items):
            comma = "," if idx < len(items) - 1 else ""
            lines.append(f"  {k:<10} = {{{v}}}{comma}")
        lines.append("}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + ("\n" if blocks else "")

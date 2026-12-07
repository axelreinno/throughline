#!/usr/bin/env python3
"""Compile W3C DTCG design tokens (tokens.json) to CSS custom properties and check text contrast.

Usage: tokens-to-css.py <tokens.json> [out.css]     (no out.css: print to stdout)

Token path color.bg → --color-bg. Aliases "{color.accent}" become var(--color-accent).
Contrast pairs come from $extensions.throughline.contrast: [["color.fg", "color.bg"], ["a", "b", "large"]].
Exit 1 when a pair is below WCAG AA (4.5:1, or 3:1 with "large") or an alias does not resolve.
"""
import json
import os
import re
import sys

ALIAS = re.compile(r"^\{([^{}]+)\}$")


def flatten(group, path=()):
    for key, node in group.items():
        if key.startswith("$") or not isinstance(node, dict):
            continue
        if "$value" in node:
            yield ".".join(path + (key,)), node["$value"]
        else:
            yield from flatten(node, path + (key,))


def css_name(path):
    return "--" + re.sub(r"[^a-zA-Z0-9-]", "-", path.replace(".", "-"))


def css_value(value, tokens):
    if isinstance(value, str):
        m = ALIAS.match(value)
        if m:
            if m.group(1) not in tokens:
                raise ValueError(f"alias {value} does not resolve")
            return f"var({css_name(m.group(1))})"
        return value
    if isinstance(value, list):  # fontFamily
        return ", ".join(f'"{v}"' if " " in v else v for v in value)
    if isinstance(value, dict) and {"value", "unit"} <= value.keys():  # newer DTCG dimension
        return f"{value['value']}{value['unit']}"
    if isinstance(value, (int, float)):
        return str(value)
    raise ValueError(f"composite value {value!r} is not supported; split it into single tokens")


def resolve(path, tokens, seen=()):
    value = tokens[path]
    m = ALIAS.match(value) if isinstance(value, str) else None
    if not m:
        return value
    if m.group(1) in seen or m.group(1) not in tokens:
        raise ValueError(f"alias loop or missing token at {path}")
    return resolve(m.group(1), tokens, seen + (path,))


def luminance(hex_colour):
    h = hex_colour.lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h[:3])
    if len(h) not in (6, 8) or not re.fullmatch(r"[0-9a-fA-F]+", h):
        raise ValueError(f"{hex_colour} is not a hex colour")
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def main(argv):
    if len(argv) not in (2, 3):
        sys.exit(__doc__)
    with open(argv[1]) as f:
        data = json.load(f)
    tokens = dict(flatten(data))
    ok = True
    lines = []
    for path, value in tokens.items():
        try:
            lines.append(f"  {css_name(path)}: {css_value(value, tokens)};")
        except ValueError as e:
            print(f"error: {path}: {e}", file=sys.stderr)
            ok = False
    css = "/* Generated from tokens.json by tokens-to-css.py. Do not edit: change the tokens and regenerate. */\n"
    css += ":root {\n" + "\n".join(lines) + "\n}\n"
    if len(argv) == 3:
        os.makedirs(os.path.dirname(argv[2]) or ".", exist_ok=True)
        with open(argv[2], "w") as f:
            f.write(css)
        print(f"wrote {len(lines)} tokens to {argv[2]}", file=sys.stderr)
    else:
        sys.stdout.write(css)
    pairs = data.get("$extensions", {}).get("throughline", {}).get("contrast", [])
    for pair in pairs:
        fg, bg, *size = pair
        need = 3.0 if size == ["large"] else 4.5
        try:
            r = ratio(resolve(fg, tokens), resolve(bg, tokens))
        except (KeyError, ValueError) as e:
            print(f"contrast {fg} on {bg}: error: {e}", file=sys.stderr)
            ok = False
            continue
        verdict = "ok" if r >= need else "FAIL"
        ok &= r >= need
        print(f"contrast {fg} on {bg}: {r:.2f}:1 (AA needs {need}:1) {verdict}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

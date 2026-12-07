#!/usr/bin/env python3
"""Compile design tokens to CSS custom properties and check text contrast.

Usage: tokens-to-css.py [--tailwind] <DESIGN.md | tokens.json> [out.css]     (no out.css: print to stdout)

--tailwind: Tailwind v4. Tokens go in an @theme block, so utilities such as bg-primary, rounded-md, p-sm and
text-body-md exist; component variables stay in :root. (Tailwind v3: use `npx @google/design.md export --format json-tailwind`.)

DESIGN.md (Google design.md format, YAML frontmatter) is the default source. Names follow the
design.md CSS export: colors.primary → --color-primary, rounded.md → --radius-md, spacing.sm → --spacing-sm,
typography.body-md → --font-/--text-/--font-weight-/--leading-/--tracking-body-md, motion.x → --duration-/--delay-/--ease-x,
components.button.textColor → --button-text-color. References "{colors.primary}" become var(--color-primary).
Contrast: every component with backgroundColor and textColor must reach WCAG AA 4.5:1.

tokens.json (W3C DTCG, e.g. from `npx @google/design.md export --format dtcg`) is also accepted:
path color.bg → --color-bg; contrast pairs from $extensions.throughline.contrast ([fg, bg] or [fg, bg, "large"]).

Exit 1 on a broken reference, an unsupported value, or a pair below AA.
"""
import json
import os
import re
import subprocess
import sys

REF = re.compile(r"^\{([^{}]+)\}$")
GENERIC_FONTS = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-serif", "ui-sans-serif",
                 "ui-monospace", "ui-rounded", "emoji", "math", "fangsong", "-apple-system", "BlinkMacSystemFont"}
GROUP_PREFIX = {"colors": "color", "rounded": "radius", "spacing": "spacing"}
TYPE_PROPS = {"fontFamily": "font", "fontSize": "text", "fontWeight": "font-weight", "lineHeight": "leading",
              "letterSpacing": "tracking", "fontFeature": "font-feature", "fontVariation": "font-variation"}
MOTION_PROPS = {"duration": "duration", "delay": "delay", "timingFunction": "ease"}


def kebab(name):
    return re.sub(r"[^a-zA-Z0-9-]", "-", re.sub(r"(?<=[a-z0-9])([A-Z])", r"-\1", str(name))).lower()


def load_frontmatter(text):
    m = re.match(r"^---[ \t]*\n(.*?)\n---[ \t]*(\n|$)", text, re.S)
    if not m:
        raise ValueError("no YAML frontmatter between --- lines")
    try:
        import yaml
        return yaml.safe_load(m.group(1)) or {}
    except ImportError:
        out = subprocess.run(["ruby", "-ryaml", "-rjson", "-e", "puts JSON.generate(YAML.safe_load(STDIN.read) || {})"],
                             input=m.group(1), capture_output=True, text=True, check=True).stdout
        return json.loads(out)


def font_list(value):
    names = [v.strip().strip("\"'") for v in (value if isinstance(value, list) else str(value).split(","))]
    return ", ".join(n if n in GENERIC_FONTS or " " not in n else f'"{n}"' for n in names if n)


def leaves(group, path=()):
    for key, node in group.items():
        if isinstance(node, dict):
            yield from leaves(node, path + (str(key),))
        else:
            yield path + (str(key),), node


# ---------- DESIGN.md ----------

def design_md(data):
    """Return (css lines, {token path: css var name}, raw values by path, contrast pairs)."""
    names, raw, lines = {}, {}, []
    for group, prefix in GROUP_PREFIX.items():
        for path, value in leaves(data.get(group) or {}):
            dotted = ".".join((group,) + path)
            names[dotted] = f"--{prefix}-" + "-".join(kebab(p) for p in path)
            raw[dotted] = value
    for name, props in (data.get("typography") or {}).items():
        for prop, value in (props or {}).items():
            if prop in TYPE_PROPS:
                names[f"typography.{name}.{prop}"] = f"--{TYPE_PROPS[prop]}-{kebab(name)}"
                raw[f"typography.{name}.{prop}"] = font_list(value) if prop == "fontFamily" else value
    for name, props in (data.get("motion") or {}).items():
        for prop, value in (props or {}).items():
            if prop in MOTION_PROPS:
                names[f"motion.{name}.{prop}"] = f"--{MOTION_PROPS[prop]}-{kebab(name)}"
                raw[f"motion.{name}.{prop}"] = value
    composite = {f"typography.{n}" for n in (data.get("typography") or {})}
    pairs = []
    for comp, props in (data.get("components") or {}).items():
        for prop, value in (props or {}).items():
            m = REF.match(value) if isinstance(value, str) else None
            if m and m.group(1) in composite:
                continue  # a composite typography reference has no single CSS value
            names[f"components.{comp}.{prop}"] = f"--{kebab(comp)}-{kebab(prop)}"
            raw[f"components.{comp}.{prop}"] = value
        if "backgroundColor" in (props or {}) and "textColor" in props:
            pairs.append((f"components.{comp}.textColor", f"components.{comp}.backgroundColor", False))
    for path, value in raw.items():
        lines.append(f"  {names[path]}: {css_value(value, names)};")
    return lines, raw, pairs


# ---------- tokens.json (DTCG) ----------

def dtcg(data):
    raw, names, lines = {}, {}, []

    def walk(group, path=()):
        for key, node in group.items():
            if key.startswith("$") or not isinstance(node, dict):
                continue
            if "$value" in node:
                dotted = ".".join(path + (key,))
                raw[dotted] = node["$value"]
                names[dotted] = "--" + "-".join(kebab(p) for p in path + (key,))
            else:
                walk(node, path + (key,))

    walk(data)
    for path, value in raw.items():
        if isinstance(value, dict) and "hex" in value:  # DTCG 2025.10 colour object
            value = raw[path] = value["hex"]
        elif isinstance(value, list):  # fontFamily
            value = raw[path] = font_list(value)
        elif isinstance(value, dict) and {"fontFamily", "fontSize"} & value.keys():
            for prop, sub in value.items():  # DTCG typography composite: one variable per property
                sub = font_list(sub) if prop == "fontFamily" else sub
                lines.append(f"  {names[path]}-{kebab(prop)}: {css_value(sub, names)};")
            continue
        lines.append(f"  {names[path]}: {css_value(value, names)};")
    pairs = [(p[0], p[1], p[2:] == ["large"]) for p in data.get("$extensions", {}).get("throughline", {}).get("contrast", [])]
    return lines, raw, pairs


# ---------- shared ----------

def css_value(value, names):
    if isinstance(value, str):
        m = REF.match(value)
        if m:
            if m.group(1) not in names:
                raise ValueError(f"reference {value} does not resolve")
            return f"var({names[m.group(1)]})"
        return value
    if isinstance(value, dict) and {"value", "unit"} <= value.keys():
        return f"{value['value']}{value['unit']}"
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"composite value {value!r} is not supported; split it into single tokens")
    return str(value)


def resolve(path, raw, seen=()):
    value = raw.get(path)
    m = REF.match(value) if isinstance(value, str) else None
    if not m:
        if value is None:
            raise ValueError(f"{path} is not defined")
        return value
    if m.group(1) in seen:
        raise ValueError(f"reference loop at {path}")
    return resolve(m.group(1), raw, seen + (path,))


def luminance(colour):
    h = str(colour).strip().lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h[:3])
    if not str(colour).strip().startswith("#") or len(h) not in (6, 8) or not re.fullmatch(r"[0-9a-fA-F]+", h):
        raise TypeError(f"{colour} is not a hex colour")
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def main(argv):
    tailwind = "--tailwind" in argv
    argv = [a for a in argv if a != "--tailwind"]
    if len(argv) not in (2, 3):
        sys.exit(__doc__)
    with open(argv[1]) as f:
        text = f.read()
    try:
        build = dtcg if argv[1].endswith(".json") else design_md
        data = json.loads(text) if build is dtcg else load_frontmatter(text)
        lines, raw, pairs = build(data)
    except Exception as e:  # unreadable YAML/JSON or an unsupported value: report it, no traceback
        print(f"error: {argv[1]}: {str(e).splitlines()[0] if str(e) else type(e).__name__}", file=sys.stderr)
        return 1
    ok = True
    css = f"/* Generated from {os.path.basename(argv[1])} by tokens-to-css.py. Do not edit: change the source and regenerate. */\n"
    if tailwind:
        theme = [l for l in lines if re.match(r"  --(color|radius|spacing|font|text|leading|tracking|duration|delay|ease)-", l)]
        rest = [l for l in lines if l not in theme]
        css += "@theme {\n" + "\n".join(theme) + "\n}\n" + (":root {\n" + "\n".join(rest) + "\n}\n" if rest else "")
    else:
        css += ":root {\n" + "\n".join(lines) + "\n}\n"
    if len(argv) == 3:
        os.makedirs(os.path.dirname(argv[2]) or ".", exist_ok=True)
        with open(argv[2], "w") as f:
            f.write(css)
        print(f"wrote {len(lines)} variables to {argv[2]}", file=sys.stderr)
    else:
        sys.stdout.write(css)
    for fg, bg, large in pairs:
        need = 3.0 if large else 4.5
        try:
            a, b = luminance(resolve(fg, raw)), luminance(resolve(bg, raw))
        except TypeError as e:
            print(f"contrast {fg} on {bg}: skipped ({e}); check it with the design.md linter", file=sys.stderr)
            continue
        except ValueError as e:
            print(f"contrast {fg} on {bg}: error: {e}", file=sys.stderr)
            ok = False
            continue
        r = (max(a, b) + 0.05) / (min(a, b) + 0.05)
        ok &= r >= need
        print(f"contrast {fg} on {bg}: {r:.2f}:1 (AA needs {need}:1) {'ok' if r >= need else 'FAIL'}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

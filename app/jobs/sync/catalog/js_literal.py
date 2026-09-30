import json
import re
from typing import Any

import json5

# GT7 catalog chunks are minified JS modules, e.g.:
#   var e={car1:{name:`Foo`,pp:`PP 1`}};export{e as Cars};
#   var e=`car24.car31.car36`.split(`.`);export{e as CarIdList};
# The JS original evals them via `new Function(...)`, i.e. executes code
# fetched from a third-party site. Instead this is a data-only parser: strip
# the trailing `export{...}`, turn template literals into JSON strings, then
# parse the result as JSON5 (unquoted keys, trailing commas). The one
# supported expression is a trailing `.split("<sep>")` on a string.
# Object keys made only of digits (`{101516:{...}}`, a GT7 track id that
# happens to look numeric) are valid JS but not JSON5, so they get quoted too.
_EXPORT_TAIL_RE = re.compile(r"export\s*\{.*?\}\s*;?\s*\Z", re.DOTALL)
_ASSIGNMENT_RE = re.compile(
    r"\A(?:const|let|var)\s+[A-Za-z_$][\w$]*\s*=\s*(.+?)\s*;?\s*\Z", re.DOTALL
)
_SPLIT_SUFFIX_RE = re.compile(r"\.split\(\s*(\"(?:[^\"\\]|\\.)*\")\s*\)\Z", re.DOTALL)
_BARE_INT_KEY_RE = re.compile(r"\d+(?=\s*:)")
_SIMPLE_ESCAPES = {"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f", "v": "\v"}


class JSLiteralParseError(Exception):
    pass


def extract_assigned_literal(js: str) -> str:
    """Port of gt7-catalog/parseChunk.ts's extractAssignedLiteral: strip a
    trailing `export { ... };` statement, then return the expression assigned
    to the module's `const`/`let`/`var` declaration."""
    no_export = _EXPORT_TAIL_RE.sub("", js).strip()
    match = _ASSIGNMENT_RE.match(no_export)

    if not match or not match.group(1):
        raise JSLiteralParseError("Could not extract module literal")

    return match.group(1)


def _read_escape(src: str, i: int) -> tuple[str, int]:
    """Decode the JS escape sequence whose backslash is at src[i]."""
    if i + 1 >= len(src):
        raise JSLiteralParseError("Dangling backslash in template literal")

    ch = src[i + 1]
    if ch in _SIMPLE_ESCAPES:
        return _SIMPLE_ESCAPES[ch], i + 2
    if ch == "0" and not src[i + 2 : i + 3].isdigit():
        return "\0", i + 2
    if ch == "\r" and src[i + 2 : i + 3] == "\n":  # line continuation
        return "", i + 3
    if ch in "\r\n":
        return "", i + 2
    if ch == "x":
        return chr(int(src[i + 2 : i + 4], 16)), i + 4
    if ch == "u":
        if src[i + 2 : i + 3] == "{":
            end = src.index("}", i)
            return chr(int(src[i + 3 : end], 16)), end + 1
        return chr(int(src[i + 2 : i + 6], 16)), i + 6

    return ch, i + 2  # \` \\ \$ \" \' and any other escaped char


def _template_literals_to_json(src: str) -> str:
    out: list[str] = []
    i, n = 0, len(src)
    # Last non-whitespace char emitted: tells a key position (after `{` or
    # `,`) apart from a number value.
    last_significant = ""

    while i < n:
        ch = src[i]

        if ch in "\"'":  # ordinary string: copy through untouched
            j = i + 1
            while j < n and src[j] != ch:
                j += 2 if src[j] == "\\" else 1
            out.append(src[i : j + 1])
            last_significant = ch
            i = j + 1
        elif ch == "`":
            chars: list[str] = []
            j = i + 1
            while j < n and src[j] != "`":
                if src[j] == "\\":
                    text, j = _read_escape(src, j)
                    chars.append(text)
                elif src[j] == "$" and src[j + 1 : j + 2] == "{":
                    raise JSLiteralParseError("Template interpolation is not supported")
                else:
                    chars.append(src[j])
                    j += 1
            if j >= n:
                raise JSLiteralParseError("Unterminated template literal")
            out.append(json.dumps("".join(chars), ensure_ascii=False))
            last_significant = '"'
            i = j + 1
        elif "0" <= ch <= "9" and last_significant in ("{", ","):
            key = _BARE_INT_KEY_RE.match(src, i)
            if key:
                out.append(json.dumps(key.group()))
                last_significant = '"'
                i = key.end()
            else:
                out.append(ch)
                last_significant = ch
                i += 1
        else:
            out.append(ch)
            if not ch.isspace():
                last_significant = ch
            i += 1

    return "".join(out)


def parse_js_module_literal(js: str) -> Any:
    try:
        expression = _template_literals_to_json(extract_assigned_literal(js))
    except (ValueError, IndexError) as err:  # bad \x / \u escapes
        raise JSLiteralParseError(f"Malformed escape sequence: {err}") from err

    separator: str | None = None
    split = _SPLIT_SUFFIX_RE.search(expression)
    if split:
        separator = json5.loads(split.group(1))
        expression = expression[: split.start()]

    try:
        value = json5.loads(expression)
    except ValueError as err:
        raise JSLiteralParseError(f"Could not parse JS literal: {err}") from err

    if separator is not None:
        if not isinstance(value, str):
            raise JSLiteralParseError(".split() is only supported on a string")
        return value.split(separator)

    return value

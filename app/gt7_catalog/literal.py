import json
import re
from typing import Any

# A catalog chunk is a JS module: `var e={car102:{id:`car102`,…}};export{e as
# Cars};`. Its object literal differs from JSON only in bare keys, template
# strings and numbers without a leading zero (`.55`), so those are rewritten;
# anything else unexpected makes the JSON parser fail instead of being guessed
# at.
_MODULE_RE = re.compile(
    r"^\s*(?:var|let|const)\s+[\w$]+\s*=\s*(.*?)\s*;\s*export\s*\{[^}]*\}\s*;?\s*$",
    re.DOTALL,
)
# Strings first: a key- or number-like text inside a string must stay as it
# is. A double-quoted string (a key such as "02e205") is JSON already.
_TOKEN_RE = re.compile(
    r'`([^`]*)`|("(?:[^"\\]|\\.)*")|([{,])\s*([\w$]+)\s*(?=:)|([:,\[]\s*-?)\.(?=\d)'
)


class JSLiteralError(ValueError):
    pass


def _to_json(literal: str) -> str:
    parts: list[str] = []
    position = 0

    for match in _TOKEN_RE.finditer(literal):
        parts.append(literal[position : match.start()])
        text, quoted, opening, key, before_dot = match.groups()

        if text is not None:
            # Escapes and interpolation have no JSON equivalent here.
            if "\\" in text or "${" in text:
                raise JSLiteralError(f"Unsupported template string: {text!r}")
            parts.append(json.dumps(text))
        elif quoted is not None:
            parts.append(quoted)
        elif key is not None:
            parts.append(f"{opening}{json.dumps(key)}")
        else:
            parts.append(f"{before_dot}0.")

        position = match.end()

    parts.append(literal[position:])
    return "".join(parts)


def parse_js_module_literal(source: str) -> Any:
    """The value a catalog chunk exports."""
    module = _MODULE_RE.match(source)

    if module is None:
        raise JSLiteralError("Not a `var x=…;export{…}` module")

    try:
        return json.loads(_to_json(module.group(1)))
    except json.JSONDecodeError as err:
        raise JSLiteralError(str(err)) from err

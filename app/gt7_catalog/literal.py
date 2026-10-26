import json
import re
from typing import Any

# A catalog chunk is a JS module: `var e={car102:{id:`car102`,…}};export{e as
# Cars};`. Its object literal differs from JSON only in bare keys and template
# strings, so those two are rewritten; anything else unexpected makes the JSON
# parser fail instead of being guessed at.
_MODULE_RE = re.compile(
    r"^\s*(?:var|let|const)\s+[\w$]+\s*=\s*(.*?)\s*;\s*export\s*\{[^}]*\}\s*;?\s*$",
    re.DOTALL,
)
# Strings first: a key-like text inside a string must stay as it is.
_TOKEN_RE = re.compile(r"`([^`]*)`|([{,])\s*([\w$]+)\s*:")


class JSLiteralError(ValueError):
    pass


def _to_json(literal: str) -> str:
    parts: list[str] = []
    position = 0

    for match in _TOKEN_RE.finditer(literal):
        parts.append(literal[position : match.start()])
        text, opening, key = match.groups()

        if text is not None:
            # Escapes and interpolation have no JSON equivalent here.
            if "\\" in text or "${" in text:
                raise JSLiteralError(f"Unsupported template string: {text!r}")
            parts.append(json.dumps(text))
        else:
            parts.append(f"{opening}{json.dumps(key)}:")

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

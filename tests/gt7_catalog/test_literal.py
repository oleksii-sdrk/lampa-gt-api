import pytest

from app.gt7_catalog.literal import JSLiteralError, parse_js_module_literal


def test_parses_bare_keys_and_template_strings():
    source = (
        "var e={car102:{id:`car102`,power_v:210,torque_v:245.5,"
        "weight_v:1e3,maxPower:`210 л. с. / 6 500 об/мин`}};"
        "export{e as Cars};"
    )

    assert parse_js_module_literal(source) == {
        "car102": {
            "id": "car102",
            "power_v": 210,
            "torque_v": 245.5,
            "weight_v": 1000.0,
            "maxPower": "210 л. с. / 6 500 об/мин",
        }
    }


def test_keeps_key_like_text_inside_strings():
    source = "var e={a:`x,{b:c`};export{e as A};"

    assert parse_js_module_literal(source) == {"a": "x,{b:c"}


def test_parses_digit_only_keys_and_arrays():
    source = "var e=[`car1`,`car2`];export{e as default};"

    assert parse_js_module_literal(source) == ["car1", "car2"]
    assert parse_js_module_literal("var e={1:`a`};export{e as A};") == {
        "1": "a"
    }


@pytest.mark.parametrize(
    "source",
    [
        "export default {a:1};",
        "var e={a:`${x}`};export{e as A};",
        "var e={a:`\\u0041`};export{e as A};",
        "var e={a:!0};export{e as A};",
    ],
)
def test_rejects_what_it_does_not_understand(source):
    with pytest.raises(JSLiteralError):
        parse_js_module_literal(source)

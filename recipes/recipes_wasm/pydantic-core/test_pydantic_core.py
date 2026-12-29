import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# pydantic_core is not imported at the top of this file: the first test has
# to be the first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Validate (Python and JSON), serialize, collect errors; plain data."""
    import json

    from pydantic_core import (
        SchemaSerializer,
        SchemaValidator,
        ValidationError,
        core_schema,
        from_json,
    )

    field = core_schema.typed_dict_field
    schema = core_schema.list_schema(
        core_schema.typed_dict_schema(
            {
                "name": field(core_schema.str_schema(min_length=1)),
                "age": field(core_schema.int_schema(ge=18)),
                "when": field(core_schema.datetime_schema()),
                "score": field(core_schema.float_schema()),
                "tags": field(
                    core_schema.with_default_schema(
                        core_schema.list_schema(core_schema.str_schema()),
                        default_factory=list,
                    )
                ),
            }
        )
    )
    validator = SchemaValidator(schema)
    serializer = SchemaSerializer(schema)

    raw = [
        {
            "name": f"n{i}",
            "age": str(18 + i),  # lax mode: a string becomes an int
            "when": f"2026-01-{1 + i % 28:02d}T12:00:00Z",
            "score": i / 4,
        }
        for i in range(n)
    ]
    validated = validator.validate_python(raw)
    assert validator.validate_json(json.dumps(raw)) == validated
    text = serializer.to_json(validated)
    assert validator.validate_json(text) == validated

    try:
        validator.validate_python(
            raw[:1] + [{"name": "", "age": 17, "when": [], "score": "a"}]
        )
        errors = None
    except ValidationError as error:
        errors = [(e["loc"], e["type"]) for e in error.errors()]
    return validated[-1], from_json(text)[-1], len(text), errors


def known_results():
    import datetime

    last, as_json, length, errors = work(3)
    assert last == {
        "name": "n2",
        "age": 20,
        "when": datetime.datetime(2026, 1, 3, 12, tzinfo=datetime.timezone.utc),
        "score": 0.5,
        "tags": [],
    }
    assert as_json == {
        "name": "n2",
        "age": 20,
        "when": "2026-01-03T12:00:00Z",
        "score": 0.5,
        "tags": [],
    }
    assert length == 227  # compact: no spaces
    assert errors == [
        ((1, "name"), "string_too_short"),
        ((1, "age"), "greater_than_equal"),
        ((1, "when"), "datetime_type"),
        ((1, "score"), "float_parsing"),
    ]


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "pydantic_core" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [200, 300, 400, 500]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_validator_of_another_thread():
    from pydantic_core import SchemaValidator, core_schema

    validator = SchemaValidator(core_schema.list_schema(core_schema.int_schema()))
    with ThreadPoolExecutor(max_workers=1) as pool:
        assert pool.submit(validator.validate_json, "[1, 2, 3]").result() == [1, 2, 3]
        assert pool.submit(validator.validate_python, ["4"]).result() == [4]


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(3)
    assert thread_pool.free() == thread_pool.size


def test_pydantic_core():
    from pydantic_core import SchemaValidator, ValidationError

    v = SchemaValidator(
        {
            'type': 'typed-dict',
            'fields': {
                'name': {
                    'type': 'typed-dict-field',
                    'schema': {
                        'type': 'str',
                    },
                },
                'age': {
                    'type': 'typed-dict-field',
                    'schema': {
                        'type': 'int',
                        'ge': 18,
                    },
                },
                'is_developer': {
                    'type': 'typed-dict-field',
                    'schema': {
                        'type': 'default',
                        'schema': {'type': 'bool'},
                        'default': True,
                    },
                },
            },
        }
    )

    r1 = v.validate_python({'name': 'Samuel', 'age': 35})
    assert r1 == {'name': 'Samuel', 'age': 35, 'is_developer': True}

    # pydantic-core can also validate JSON directly
    r2 = v.validate_json('{"name": "Samuel", "age": 35}')
    assert r1 == r2

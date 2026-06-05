from app.utils.json import parse_json_object


def test_parse_json_object_handles_markdown_fences():
    assert parse_json_object('```json\n{"name":"Ada"}\n```') == {"name": "Ada"}

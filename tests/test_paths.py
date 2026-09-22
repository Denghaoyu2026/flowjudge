from flowjudge.infer.paths import template_path


def test_int_id():
    assert template_path("http://localhost/users/12") == "/users/{id}"


def test_uuid():
    u = "http://localhost/orders/123e4567-e89b-12d3-a456-426614174000"
    assert template_path(u) == "/orders/{uuid}"


def test_keeps_v1():
    assert template_path("http://localhost/api/v1/users") == "/api/v1/users"


def test_hash():
    h = "a" * 16
    assert template_path(f"http://localhost/blob/{h}") == "/blob/{hash}"

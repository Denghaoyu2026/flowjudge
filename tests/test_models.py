from flowjudge.models import EndpointKey, FieldEvidence, InferredField


def test_endpoint_key_frozen():
    k = EndpointKey(method="GET", path_template="/users/{id}", status=200)
    assert k.method == "GET"
    try:
        k.method = "POST"
        raised = False
    except Exception:
        raised = True
    assert raised

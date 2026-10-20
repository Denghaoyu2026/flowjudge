from flowjudge.report.compare import evaluate, predict_flowjudge, predict_naive, render_markdown


def test_flowjudge_precision_beats_naive_on_false_positives():
    naive = evaluate(predict_naive)
    fj = evaluate(predict_flowjudge)
    assert naive["fp"] > fj["fp"]
    assert fj["precision"] > naive["precision"]
    assert fj["tp"] >= naive["tp"]


def test_compare_markdown_mentions_s1_and_metrics():
    md = render_markdown()
    assert "S1" in md
    assert "精确率" in md
    assert "FlowJudge" in md
    assert "Naive" in md

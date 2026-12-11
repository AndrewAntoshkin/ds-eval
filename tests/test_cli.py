from pathlib import Path
from typer.testing import CliRunner

from ds_eval.cli import app

runner = CliRunner()


def test_list_smoke():
    result = runner.invoke(app, ["list", "--suite", "smoke"])
    assert result.exit_code == 0, result.output
    assert "component-select-001" in result.output
    assert "adversarial-color-001" in result.output


def test_run_fixture_with_min_score_gates(tmp_path: Path):
    good_dir = tmp_path / "good"
    ok = runner.invoke(
        app,
        ["run", "--model", "fixture", "--suite", "smoke", "--output", str(good_dir), "--min-score", "40", "--min-ds", "95"],
    )
    assert ok.exit_code == 0, ok.output
    assert (good_dir / "summary.json").exists()

    fail = runner.invoke(
        app,
        ["run", "--model", "fixture-naive", "--suite", "smoke", "--output", str(tmp_path / "naive"), "--min-ds", "50"],
    )
    assert fail.exit_code == 1
    assert "GATE FAILED" in fail.output


def test_compare_fail_on_regression_gate(tmp_path: Path):
    good_dir = tmp_path / "good"
    naive_dir = tmp_path / "naive"
    assert runner.invoke(app, ["run", "--model", "fixture", "--suite", "smoke", "--output", str(good_dir)]).exit_code == 0
    assert runner.invoke(app, ["run", "--model", "fixture-naive", "--suite", "smoke", "--output", str(naive_dir)]).exit_code == 0

    regressed = runner.invoke(
        app,
        ["compare", str(good_dir), str(naive_dir), "--fail-on-regression", "--max-drop", "5"],
    )
    assert regressed.exit_code == 1
    assert "GATE FAILED" in regressed.output

    improved = runner.invoke(
        app,
        ["compare", str(naive_dir), str(good_dir), "--fail-on-regression", "--max-drop", "5"],
    )
    assert improved.exit_code == 0, improved.output

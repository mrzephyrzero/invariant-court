# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
from invariant_court.cli import main


def test_full_flow(tmp_path, capsys):
    d = str(tmp_path)
    assert main(["--dir", d, "hunt", "shop:average", "--max-examples", "50"]) == 0
    assert "1 new case" in capsys.readouterr().out

    assert main(["--dir", d, "docket", "--format", "markdown"]) == 0
    out = capsys.readouterr().out
    assert "ZeroDivisionError" in out
    fp = out.split("court rule ")[1].split()[0]

    assert main(["--dir", d, "rule", fp, "bug", "--note", "empty list must return 0"]) == 0
    capsys.readouterr()
    assert main(["--dir", d, "docket"]) == 0
    assert "Nothing to rule on today." in capsys.readouterr().out

    out_file = tmp_path / "test_regressions.py"
    assert main(["--dir", d, "export", "--out", str(out_file)]) == 0
    assert out_file.exists()


def test_bad_target_exits_2(tmp_path, capsys):
    assert main(["--dir", str(tmp_path), "hunt", "shop:untyped"]) == 2
    assert "x" in capsys.readouterr().err


def test_unknown_fingerprint_exits_2(tmp_path, capsys):
    assert main(["--dir", str(tmp_path), "rule", "deadbeef", "bug"]) == 2

"""Regression tests for issue #2011 — InvalidCompilation should not dump Python traceback."""
from unittest.mock import patch

import pytest
from crytic_compile.platform.exceptions import InvalidCompilation

from slither.__main__ import main_impl


def test_invalid_compilation_no_traceback(caplog, capsys):
    """Test that InvalidCompilation errors produce a clean message without Python traceback.

    Regression test for https://github.com/crytic/slither/issues/2011.
    """
    error_message = "Solidity version not found: STDOUT: STDERR: No solc version set."

    with patch("slither.__main__.process_all", side_effect=InvalidCompilation(error_message)):
        with patch("sys.argv", ["slither", "test.sol"]):
            with pytest.raises(SystemExit) as exc_info:
                main_impl(all_detector_classes=[], all_printer_classes=[])

    # Should exit with -1 (compilation failure)
    assert exc_info.value.code == -1

    # Capture all output
    captured = capsys.readouterr()
    combined_output = captured.err + captured.out + "\n".join(
        str(r.message) for r in caplog.records
    )

    # The compilation error message should appear in the output
    assert error_message in combined_output or "Compilation error" in combined_output

    # Python traceback should NOT appear for user-facing compilation errors
    traceback_count = combined_output.count("Traceback (most recent call last):")
    assert traceback_count == 0, (
        f"Expected no Python traceback for InvalidCompilation, "
        f"found {traceback_count} occurrence(s). "
        f"Full output:\n{combined_output}"
    )

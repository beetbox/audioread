from io import BytesIO
from unittest.mock import MagicMock

from audioread.ffdec import FFmpegAudioFile


def _make_reader_with_proc(proc):
    reader = FFmpegAudioFile.__new__(FFmpegAudioFile)
    reader.proc = proc
    reader.stdout_reader = MagicMock()
    reader.stderr_reader = MagicMock()
    return reader


def test_close_ignores_permission_error_on_kill():
    proc = MagicMock()
    proc.returncode = None
    proc.stdout = BytesIO()
    proc.stderr = BytesIO()
    proc.kill.side_effect = PermissionError(13, "Access is denied", None, 5)

    reader = _make_reader_with_proc(proc)
    with reader:
        pass

    proc.poll.assert_called_once()
    proc.kill.assert_called_once()
    proc.wait.assert_not_called()
    reader.stderr_reader.join.assert_called_once()
    reader.stdout_reader.join.assert_called_once()
    assert proc.stdout.closed
    assert proc.stderr.closed


def test_close_ignores_process_lookup_error_on_kill():
    proc = MagicMock()
    proc.returncode = None
    proc.stdout = BytesIO()
    proc.stderr = BytesIO()
    proc.kill.side_effect = ProcessLookupError("No such process")

    reader = _make_reader_with_proc(proc)
    reader.close()

    proc.kill.assert_called_once()
    proc.wait.assert_not_called()
    assert proc.stdout.closed
    assert proc.stderr.closed


def test_close_waits_when_kill_succeeds():
    proc = MagicMock()
    proc.returncode = None
    proc.stdout = BytesIO()
    proc.stderr = BytesIO()

    reader = _make_reader_with_proc(proc)
    reader.close()

    proc.kill.assert_called_once()
    proc.wait.assert_called_once()
    reader.stderr_reader.join.assert_called_once()
    reader.stdout_reader.join.assert_called_once()
    assert proc.stdout.closed
    assert proc.stderr.closed

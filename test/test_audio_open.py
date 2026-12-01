from pathlib import Path

import pytest

import audioread
from audioread.exceptions import DecodeError, NoBackendError
from audioread.rawread import RawAudioFile


class _FailingBackend:
    def __init__(self, path):
        raise DecodeError("cannot decode")


def test_no_backend_error_includes_path_and_tried_backends(tmp_path):
    non_audio = tmp_path / "not_audio.txt"
    non_audio.write_bytes(b"not an audio file")

    with pytest.raises(NoBackendError) as exc_info:
        audioread.audio_open(str(non_audio), backends=[RawAudioFile, _FailingBackend])

    msg = str(exc_info.value)
    assert "not_audio.txt" in msg
    assert "RawAudioFile" in msg
    assert "_FailingBackend" in msg


def test_no_backend_error_when_no_backends_available(tmp_path):
    sample = tmp_path / "sample.mp3"

    with pytest.raises(NoBackendError) as exc_info:
        audioread.audio_open(str(sample), backends=[])

    msg = str(exc_info.value)
    assert "sample.mp3" in msg
    assert "no backends" in msg.lower()


def test_no_backend_error_pathlike_and_empty_init(tmp_path):
    sample = Path(tmp_path / "track.ogg")

    with pytest.raises(NoBackendError) as exc_info:
        audioread.audio_open(sample, backends=[_FailingBackend])

    assert isinstance(exc_info.value, DecodeError)
    msg = str(exc_info.value)
    assert "track.ogg" in msg
    assert "_FailingBackend" in msg
    assert str(NoBackendError()) == ""

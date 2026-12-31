"""Photo and video analysis, which needs OpenCV (cv2) to be installed."""

import base64
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from app.services.ai_client import AIClient

FRAME_WIDTH = 800
FRAME_HEIGHT = 400
JPEG_SIGNATURE = b"\xff\xd8\xff"


class FakeMessages:
    """Stands in for the Anthropic API and keeps the content it receives."""

    def __init__(self) -> None:
        self.content: list[dict[str, Any]] = []

    def create(self, **kwargs: Any) -> SimpleNamespace:
        self.content = kwargs["messages"][0]["content"]
        return SimpleNamespace(content=[SimpleNamespace(text='{"category": "fire", "urgency": 4}')])


@pytest.fixture
def fake_messages() -> FakeMessages:
    return FakeMessages()


@pytest.fixture
def client(
    fake_messages: FakeMessages, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> AIClient:
    # Media URLs are read relative to the current folder.
    monkeypatch.chdir(tmp_path)
    (tmp_path / "uploads").mkdir()
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    ai_client = AIClient()
    monkeypatch.setattr(ai_client, "_anthropic_module", SimpleNamespace())
    monkeypatch.setattr(ai_client, "_client", SimpleNamespace(messages=fake_messages))
    return ai_client


def _images(messages: FakeMessages) -> list[dict[str, Any]]:
    return [block["source"] for block in messages.content if block["type"] == "image"]


def _write_video(path: Path, frame_count: int = 12) -> None:
    import cv2
    import numpy as np

    writer = cv2.VideoWriter(
        str(path), cv2.VideoWriter_fourcc(*"mp4v"), 10, (FRAME_WIDTH, FRAME_HEIGHT)
    )
    assert writer.isOpened()
    for index in range(frame_count):
        writer.write(np.full((FRAME_HEIGHT, FRAME_WIDTH, 3), index * 20, dtype=np.uint8))
    writer.release()


def test_photo_is_sent_to_the_ai(client: AIClient, fake_messages: FakeMessages) -> None:
    photo = JPEG_SIGNATURE + b"photo"
    Path("uploads/photo.jpg").write_bytes(photo)

    result = client.classify_incident("Smoke", media_url="/uploads/photo.jpg")

    assert result["category"] == "fire"
    assert "error" not in result
    (image,) = _images(fake_messages)
    assert image["media_type"] == "image/jpeg"
    assert base64.b64decode(image["data"]) == photo


def test_video_frames_are_sent_to_the_ai(client: AIClient, fake_messages: FakeMessages) -> None:
    import cv2
    import numpy as np

    _write_video(Path("uploads/video.mp4"))

    result = client.classify_incident("Smoke", media_url="/uploads/video.mp4")

    assert result["category"] == "fire"
    images = _images(fake_messages)
    assert len(images) == 3
    for image in images:
        assert image["media_type"] == "image/jpeg"
        jpeg = np.frombuffer(base64.b64decode(image["data"]), dtype=np.uint8)
        frame = cv2.imdecode(jpeg, cv2.IMREAD_COLOR)
        # Large frames are scaled down so that the longest side is 600 px.
        assert frame.shape[:2] == (300, 600)

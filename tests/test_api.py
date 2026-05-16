from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app, get_provider, get_settings, get_store
from app.providers.base import DownloadedArtifact
from app.storage import ArtifactStore


class FakeProvider:
    async def download(self, package_id: str, destination_dir: Path) -> DownloadedArtifact:
        artifact_path = destination_dir / f"{package_id}.apk"
        artifact_path.write_bytes(b"fake apk")
        return DownloadedArtifact(path=artifact_path, filename=artifact_path.name)


def test_create_download_with_fake_provider(tmp_path: Path):
    settings = Settings(ARTIFACTS_DIR=tmp_path, PUBLIC_BASE_URL="https://api.example.test")
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_store] = lambda: ArtifactStore(tmp_path)
    app.dependency_overrides[get_provider] = lambda: FakeProvider()

    try:
        client = TestClient(app)
        response = client.post(
            "/downloads",
            json={"url": "https://play.google.com/store/apps/details?id=com.example.app"},
        )
        payload = response.json()
        artifact_response = client.get(f"/artifacts/{payload['artifact_id']}")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 201
    assert payload["package_id"] == "com.example.app"
    assert payload["filename"] == "com.example.app.apk"
    assert payload["download_url"].startswith("https://api.example.test/artifacts/")
    assert artifact_response.status_code == 200
    assert artifact_response.content == b"fake apk"


def test_create_download_rejects_invalid_url(tmp_path: Path):
    settings = Settings(ARTIFACTS_DIR=tmp_path)
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_store] = lambda: ArtifactStore(tmp_path)
    app.dependency_overrides[get_provider] = lambda: FakeProvider()

    try:
        client = TestClient(app)
        response = client.post("/downloads", json={"url": "https://example.com/app"})
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 422

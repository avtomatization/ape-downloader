import shutil
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from app.providers.base import DownloadedArtifact


@dataclass(frozen=True)
class StoredArtifact:
    artifact_id: str
    path: Path
    filename: str


class ArtifactNotFoundError(FileNotFoundError):
    pass


class ArtifactStore:
    def __init__(self, root_dir: Path):
        self._root_dir = root_dir
        self._tmp_dir = root_dir / ".tmp"
        self._root_dir.mkdir(parents=True, exist_ok=True)
        self._tmp_dir.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def staging_dir(self):
        with tempfile.TemporaryDirectory(dir=self._tmp_dir) as directory:
            yield Path(directory)

    def save(self, artifact: DownloadedArtifact) -> StoredArtifact:
        artifact_id = uuid4().hex
        target_dir = self._root_dir / artifact_id
        target_dir.mkdir(parents=True, exist_ok=False)
        target_path = target_dir / artifact.filename

        shutil.move(str(artifact.path), target_path)
        return StoredArtifact(
            artifact_id=artifact_id,
            path=target_path,
            filename=artifact.filename,
        )

    def get(self, artifact_id: str) -> StoredArtifact:
        artifact_dir = self._root_dir / artifact_id
        if not artifact_dir.is_dir():
            raise ArtifactNotFoundError(artifact_id)

        files = [path for path in artifact_dir.iterdir() if path.is_file()]
        if len(files) != 1:
            raise ArtifactNotFoundError(artifact_id)

        path = files[0]
        return StoredArtifact(artifact_id=artifact_id, path=path, filename=path.name)

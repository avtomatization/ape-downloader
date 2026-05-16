from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class DownloadedArtifact:
    path: Path
    filename: str


class DownloadProviderError(RuntimeError):
    pass


class DownloadProvider(Protocol):
    async def download(self, package_id: str, destination_dir: Path) -> DownloadedArtifact:
        pass

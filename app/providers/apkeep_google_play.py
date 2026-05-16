import asyncio
import os
import shutil
from pathlib import Path

from app.config import Settings
from app.providers.base import DownloadedArtifact, DownloadProviderError


class ApkeepGooglePlayProvider:
    def __init__(self, settings: Settings):
        self._settings = settings

    async def download(self, package_id: str, destination_dir: Path) -> DownloadedArtifact:
        if not self._settings.google_play_email or not self._settings.google_play_aas_token:
            raise DownloadProviderError(
                "Google Play credentials are not configured. Set GOOGLE_PLAY_EMAIL and GOOGLE_PLAY_AAS_TOKEN."
            )

        destination_dir.mkdir(parents=True, exist_ok=True)

        command = [
            self._settings.apkeep_bin,
            "-a",
            package_id,
            "-d",
            "google-play",
            "-e",
            self._settings.google_play_email,
            "-t",
            self._settings.google_play_aas_token,
            str(destination_dir),
        ]

        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=self._subprocess_env(),
            )
        except FileNotFoundError as exc:
            raise DownloadProviderError(
                f"Downloader binary '{self._settings.apkeep_bin}' was not found."
            ) from exc

        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=self._settings.download_timeout_seconds,
            )
        except TimeoutError as exc:
            process.kill()
            await process.communicate()
            raise DownloadProviderError("Google Play download timed out.") from exc

        if process.returncode != 0:
            message = (stderr or stdout).decode("utf-8", errors="replace").strip()
            raise DownloadProviderError(
                f"Google Play download failed: {self._redact_credentials(message)}"
            )

        return self._find_downloaded_artifact(package_id, destination_dir)

    def _subprocess_env(self) -> dict[str, str]:
        env = os.environ.copy()
        env.pop("GOOGLE_PLAY_AAS_TOKEN", None)
        return env

    def _find_downloaded_artifact(
        self, package_id: str, destination_dir: Path
    ) -> DownloadedArtifact:
        files = [path for path in destination_dir.rglob("*") if path.is_file()]
        if not files:
            raise DownloadProviderError("Downloader completed without producing an artifact.")

        if len(files) == 1:
            artifact_path = files[0]
            return DownloadedArtifact(path=artifact_path, filename=artifact_path.name)

        archive_path = shutil.make_archive(
            str(destination_dir.parent / package_id),
            "zip",
            root_dir=destination_dir,
        )
        path = Path(archive_path)
        return DownloadedArtifact(path=path, filename=path.name)

    def _redact_credentials(self, message: str) -> str:
        redacted = message
        for secret in (
            self._settings.google_play_email,
            self._settings.google_play_aas_token,
        ):
            if secret:
                redacted = redacted.replace(secret, "[redacted]")
        return redacted

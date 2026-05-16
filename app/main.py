from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import FileResponse

from app.config import Settings, get_settings
from app.play_url import PlayUrlError, extract_package_id
from app.providers.apkeep_google_play import ApkeepGooglePlayProvider
from app.providers.base import DownloadProvider, DownloadProviderError
from app.schemas import DownloadRequest, DownloadResponse, HealthResponse
from app.storage import ArtifactNotFoundError, ArtifactStore


def get_store(settings: Annotated[Settings, Depends(get_settings)]) -> ArtifactStore:
    return ArtifactStore(settings.artifacts_dir)


def get_provider(settings: Annotated[Settings, Depends(get_settings)]) -> DownloadProvider:
    return ApkeepGooglePlayProvider(settings)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    settings.artifacts_dir.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(title="APK Download Service", lifespan=lifespan)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post(
    "/downloads",
    response_model=DownloadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_download(
    payload: DownloadRequest,
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
    store: Annotated[ArtifactStore, Depends(get_store)],
    provider: Annotated[DownloadProvider, Depends(get_provider)],
) -> DownloadResponse:
    try:
        package_id = extract_package_id(payload.url)
    except PlayUrlError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    try:
        with store.staging_dir() as staging_dir:
            downloaded = await provider.download(package_id, staging_dir)
            stored = store.save(downloaded)
    except DownloadProviderError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    download_url = build_download_url(request, settings, stored.artifact_id)
    return DownloadResponse(
        package_id=package_id,
        artifact_id=stored.artifact_id,
        filename=stored.filename,
        download_url=download_url,
    )


@app.get("/artifacts/{artifact_id}")
async def get_artifact(
    artifact_id: str,
    store: Annotated[ArtifactStore, Depends(get_store)],
) -> FileResponse:
    try:
        artifact = store.get(artifact_id)
    except ArtifactNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found",
        ) from exc

    return FileResponse(
        path=artifact.path,
        filename=artifact.filename,
        media_type="application/octet-stream",
    )


def build_download_url(request: Request, settings: Settings, artifact_id: str) -> str:
    base_url = settings.public_base_url.rstrip("/")
    if not base_url:
        base_url = str(request.base_url).rstrip("/")
    return f"{base_url}/artifacts/{artifact_id}"

from pydantic import BaseModel, Field


class DownloadRequest(BaseModel):
    url: str = Field(..., min_length=1)


class DownloadResponse(BaseModel):
    package_id: str
    artifact_id: str
    filename: str
    download_url: str


class HealthResponse(BaseModel):
    status: str

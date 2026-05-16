# APK Download Service

FastAPI service that accepts a Google Play app URL, extracts the Android package id, downloads the APK artifact through Google Play credentials, and exposes the saved file through a local download endpoint.

## Requirements

- Python 3.11+
- `apkeep` installed and available on `PATH`
- Google Play email and AAS token for `apkeep`

## Configuration

Use environment variables or a local `.env` file:

```shell
GOOGLE_PLAY_EMAIL=someone@gmail.com
GOOGLE_PLAY_AAS_TOKEN=aas_token_here
APKEEP_BIN=apkeep
ARTIFACTS_DIR=data/artifacts
DOWNLOAD_TIMEOUT_SECONDS=600
PUBLIC_BASE_URL=http://localhost:8000
```

Credentials are read from the server environment and are never accepted in API request bodies.

## Run Locally

```shell
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

## API

Health check:

```shell
curl http://localhost:8000/health
```

Start a download:

```shell
curl -X POST http://localhost:8000/downloads \
  -H "Content-Type: application/json" \
  -d '{"url":"https://play.google.com/store/apps/details?id=com.example.app"}'
```

Example response:

```json
{
  "package_id": "com.example.app",
  "artifact_id": "5f3b8d4d7d3442d99d84d75ac063cf1e",
  "filename": "com.example.app.apk",
  "download_url": "http://localhost:8000/artifacts/5f3b8d4d7d3442d99d84d75ac063cf1e"
}
```

Download the saved artifact with the returned `download_url`.

## Manual Downloader Smoke Test

Before testing the service with real credentials, confirm `apkeep` works directly:

```shell
apkeep -a com.example.app -d google-play -e "$GOOGLE_PLAY_EMAIL" -t "$GOOGLE_PLAY_AAS_TOKEN" /tmp/apkeep-test
```

## Tests

```shell
pytest
```

Automated tests mock the Google Play provider, so they do not require real credentials.

# backend-toolkit-config

Typed application settings for FastAPI backends. Values are loaded from environment variables and `.env` files with nested config groups (`app`, `server`, `database`, `auth`, `logging`, `storage`, `page`).

## Requirements

- Python 3.14+

## Install from GitHub

This package is not published on PyPI. Install it directly from the repository.

**pip**

```bash
pip install git+https://github.com/JavadKhanloo/backend-toolkit-config.git
```

**uv**

```bash
uv add git+https://github.com/JavadKhanloo/backend-toolkit-config.git
```

A specific branch, tag, or commit:

```bash
pip install git+https://github.com/JavadKhanloo/backend-toolkit-config.git@master
uv add git+https://github.com/JavadKhanloo/backend-toolkit-config.git@master
```

After install, import it as `backend_toolkit_config`:

```python
from backend_toolkit_config import AppSettings, get_settings
```

## Configuration

Copy [`.env.example`](.env.example) to `.env` and fill in the required values. Nested settings use `__` as the delimiter.

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `APP__NAME` | no | `FastAPI Application` | Application name |
| `APP__ENVIRONMENT` | no | `development` | `development`, `testing`, `staging`, or `production` |
| `APP__DEBUG` | no | `false` | Debug mode |
| `SERVER__HOST` | no | `0.0.0.0` | Bind host |
| `SERVER__PORT` | no | `8000` | Bind port (`1`–`65535`) |
| `DATABASE__URL` | **yes** | — | Database connection URL |
| `DATABASE__POOL_SIZE` | no | `5` | Connection pool size (`>= 1`) |
| `DATABASE__MAX_OVERFLOW` | no | `10` | Extra connections beyond the pool (`>= 0`) |
| `DATABASE__ECHO` | no | `false` | Echo SQL statements |
| `DATABASE__MODELS` | no | `app.models` | Module imported before Alembic autogenerate |
| `DATABASE__MIGRATIONS_DIR` | no | `alembic` | Alembic script directory |
| `DATABASE__RUN_MIGRATIONS` | no | `false` | Apply `upgrade head` when the FastAPI app starts |
| `AUTH__BACKEND` | no | `keycloak` | Auth backend (`keycloak` or `memory`) |
| `AUTH__SERVER_URL` | no | `http://localhost:8080` | Keycloak base URL for token and JWKS calls |
| `AUTH__PUBLIC_URL` | no | — | Browser-facing Keycloak URL whose issuer is also accepted |
| `AUTH__REALM` | no | `app` | Keycloak realm |
| `AUTH__CLIENT_ID` | no | `backend` | OAuth2 client id |
| `AUTH__CLIENT_SECRET` | no | — | OAuth2 client secret |
| `AUTH__AUDIENCE` | no | — | Expected JWT audience |
| `AUTH__ISSUER` | no | — | Override the expected JWT issuer |
| `AUTH__VERIFY_AUDIENCE` | no | `false` | Verify the JWT `aud` claim |
| `AUTH__ALGORITHMS` | no | `RS256` | Comma-separated JWT algorithms |
| `AUTH__SCOPE` | no | `openid profile email` | Scopes requested on password login |
| `AUTH__TIMEOUT` | no | `10` | HTTP timeout in seconds |
| `AUTH__ADMIN_ROLE` | no | `admin` | Role required for user and role management |
| `AUTH__ADMIN_USERNAME` | no | — | Master-realm admin used for user and role management |
| `AUTH__ADMIN_PASSWORD` | no | — | Password for `AUTH__ADMIN_USERNAME` |
| `AUTH__ADMIN_REALM` | no | `master` | Realm used with the admin username |
| `AUTH__ADMIN_CLIENT_ID` | no | — | Client used for admin API tokens |
| `AUTH__ADMIN_CLIENT_SECRET` | no | — | Secret for the admin client |
| `LOGGING__LEVEL` | no | `INFO` | Log level |
| `LOGGING__ENVIRONMENT` | no | `development` | `development` (console) or `production` (JSON) |
| `LOGGING__COLORS` | no | `true` | ANSI colors for development logs |
| `LOGGING__CONSOLE` | no | `true` | Write logs to stdout |
| `LOGGING__FILE` | no | — | Optional rotating log file |
| `LOGGING__FILE_MAX_BYTES` | no | `10485760` | Rotate after this many bytes |
| `LOGGING__FILE_BACKUP_COUNT` | no | `5` | Rotated files to keep |
| `STORAGE__BACKEND` | no | `file` | Storage backend (`file` or `s3`) |
| `STORAGE__ROOT` | no | `./storage` | Local directory for the file backend |
| `STORAGE__BUCKET` | no | `app` | S3 / MinIO bucket name |
| `STORAGE__ENDPOINT_URL` | no | — | S3-compatible endpoint |
| `STORAGE__ACCESS_KEY` | no | — | S3 / MinIO access key |
| `STORAGE__SECRET_KEY` | no | — | S3 / MinIO secret key |
| `STORAGE__REGION` | no | `us-east-1` | S3 region name |
| `STORAGE__USE_SSL` | no | `false` | Use TLS when talking to S3 / MinIO |
| `STORAGE__PUBLIC_URL` | no | — | Public base URL for stored objects |
| `STORAGE__PRESIGN_EXPIRES` | no | `3600` | Presigned URL lifetime in seconds |
| `STORAGE__CREATE_BUCKET` | no | `false` | Create the S3 bucket on startup |
| `PAGE__DEFAULT_PAGE_SIZE` | no | `20` | Default list page size |
| `PAGE__MAX_PAGE_SIZE` | no | `100` | Maximum allowed page size |

Environment variables override values from `.env`. Extra unknown variables are ignored.

## FastAPI example

Install this package in your FastAPI project, then inject settings with `Depends(get_settings)`. The cached `get_settings()` helper loads configuration once.

```python
from fastapi import Depends, FastAPI

from backend_toolkit_config import AppSettings, get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
)


@app.get("/health")
def health(settings: AppSettings = Depends(get_settings)) -> dict[str, object]:
    return {
        "status": "ok",
        "name": settings.app.name,
        "environment": settings.app.environment.value,
        "debug": settings.app.debug,
    }


@app.get("/config")
def read_public_config(
    settings: AppSettings = Depends(get_settings),
) -> dict[str, object]:
    return {
        "app": {
            "name": settings.app.name,
            "environment": settings.app.environment.value,
        },
        "server": {
            "host": settings.server.host,
            "port": settings.server.port,
        },
        "database": {
            "pool_size": settings.database.pool_size,
            "echo": settings.database.echo,
        },
        "logging": {
            "level": settings.logging.level,
            "environment": settings.logging.environment,
            "console": settings.logging.console,
            "file": settings.logging.file,
        },
        "auth": {
            "backend": settings.auth.backend,
            "realm": settings.auth.realm,
            "client_id": settings.auth.client_id,
        },
        "storage": {
            "backend": settings.storage.backend,
            "bucket": settings.storage.bucket,
        },
    }
```

A runnable copy lives in [`examples/fastapi_app.py`](examples/fastapi_app.py).

From this repository:

```bash
cp .env.example .env
uv run --with fastapi --with "uvicorn[standard]" uvicorn examples.fastapi_app:app --reload
```

From another project, after installing the GitHub package and FastAPI:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

`get_settings()` is cached. Call `get_settings.cache_clear()` in tests when environment variables change between cases.

## Development

```bash
uv sync --group dev
uv run pytest -v
```

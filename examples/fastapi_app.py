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
            "json_logs": settings.logging.json_logs,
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

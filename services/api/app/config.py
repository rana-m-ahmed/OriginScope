"""Private local deployment defaults; no implicit hosted mode."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Settings:
    data_dir: Path = field(default_factory=lambda: Path(os.getenv("ORIGINSCOPE_DATA", ".data")).resolve())
    frontend_origin: str | None = field(default_factory=lambda: os.getenv("ORIGINSCOPE_FRONTEND_ORIGIN") or None)
    gateway_secret: str | None = field(
        default_factory=lambda: os.getenv("ORIGINSCOPE_GATEWAY_SECRET") or None, repr=False
    )
    max_bytes: int = 20 * 1024 * 1024
    max_pixels: int = 30_000_000
    max_dimension: int = 16000
    token_hours: int = field(default_factory=lambda: int(os.getenv("ORIGINSCOPE_TOKEN_HOURS", "24")))
    max_pending_jobs: int = 100
    lease_seconds: int = 120
    max_attempts: int = 3
    trust_anchors: Path | None = field(
        default_factory=lambda: (
            Path(os.environ["ORIGINSCOPE_TRUST_ANCHORS"]).resolve()
            if os.getenv("ORIGINSCOPE_TRUST_ANCHORS")
            else None
        )
    )


    def __post_init__(self):
        if bool(self.frontend_origin) != bool(self.gateway_secret):
            raise ValueError("Hosted gateway and frontend origin must be configured together.")
        if self.frontend_origin:
            origin = urlsplit(self.frontend_origin)
            if (
                origin.scheme != "https" and self.frontend_origin not in LOCAL_ORIGINS
                or not origin.hostname
                or origin.username or origin.password or origin.path or origin.query or origin.fragment
                or len(self.gateway_secret or "") < 32
            ):
                raise ValueError("Gateway requires an exact origin and a secret of at least 32 characters.")

    @property
    def browser_origins(self) -> frozenset[str]:
        return frozenset({self.frontend_origin}) if self.frontend_origin else LOCAL_ORIGINS

    @property
    def secure_session(self) -> bool:
        return bool(self.frontend_origin and self.frontend_origin.startswith("https://"))


LOCAL_ORIGINS = frozenset({"http://localhost:3000", "http://127.0.0.1:3000"})

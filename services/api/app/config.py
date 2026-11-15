"""Private local deployment defaults; no implicit hosted mode."""

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_dir: Path = field(default_factory=lambda: Path(os.getenv("ORIGINSCOPE_DATA", ".data")).resolve())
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

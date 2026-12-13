"""Structlog configuration: one run.log per logical folder (paper logs/<name>/)."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import structlog

_CONFIGURED = False

_PRE_CHAIN: list[Any] = [
    structlog.contextvars.merge_contextvars,
    structlog.stdlib.add_log_level,
    structlog.stdlib.add_logger_name,
    structlog.processors.TimeStamper(fmt="iso"),
    structlog.processors.StackInfoRenderer(),
    structlog.processors.format_exc_info,
]


def _ensure_structlog() -> None:
    global _CONFIGURED
    if _CONFIGURED:
        return
    structlog.configure(
        processors=[
            *_PRE_CHAIN,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    _CONFIGURED = True


def log_dir_for_paper(paper_dir: Path, component: str) -> Path:
    """Directory that receives run.log for a pipeline component (stage or pipeline)."""
    return paper_dir / "logs" / component


def bind_folder_logger(log_dir: Path, component: str) -> structlog.stdlib.BoundLogger:
    """Bind a logger that appends JSON to log_dir/run.log and mirrors to stderr."""
    _ensure_structlog()
    log_dir.mkdir(parents=True, exist_ok=True)
    logger_key = f"second_look.{component}.{log_dir.resolve()}"
    stdlib = logging.getLogger(logger_key)
    if not stdlib.handlers:
        stdlib.setLevel(logging.INFO)
        file_handler = logging.FileHandler(log_dir / "run.log", encoding="utf-8")
        stream_handler = logging.StreamHandler()
        file_handler.setFormatter(
            structlog.stdlib.ProcessorFormatter(
                processor=structlog.processors.JSONRenderer(),
                foreign_pre_chain=_PRE_CHAIN,
            )
        )
        stream_handler.setFormatter(
            structlog.stdlib.ProcessorFormatter(
                processor=structlog.dev.ConsoleRenderer(),
                foreign_pre_chain=_PRE_CHAIN,
            )
        )
        stdlib.addHandler(file_handler)
        stdlib.addHandler(stream_handler)
        stdlib.propagate = False

    return structlog.wrap_logger(stdlib).bind(component=component)

#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from typing import Any


def envelope(tool: str, result: Any = None, *, ok: bool = True, warnings: list[str] | None = None, error: dict | None = None) -> dict:
    """Return the forward-compatible JSON envelope used by new tools.

    Existing tools are intentionally not rewritten in one release; new tools should use
    this shape and older tools may migrate when real changes touch them.
    """
    payload = {
        "ok": bool(ok),
        "tool": tool,
        "result": result,
        "warnings": list(warnings or []),
    }
    if error is not None:
        payload["error"] = error
    return payload


def emit(payload: dict, *, stream=None) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=stream or sys.stdout)

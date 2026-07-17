"""Verify that the demo-first course setup is ready."""

from __future__ import annotations

import json
import shutil
import sys
from dataclasses import dataclass
from importlib.util import find_spec
from typing import Any, Literal
from urllib.error import URLError
from urllib.parse import urljoin
from urllib.request import urlopen

from langchain_intro_deepagents.settings import Settings


@dataclass(frozen=True)
class CheckResult:
    """One setup check result."""

    name: str
    status: Literal["OK", "WARN", "FAIL"]
    detail: str


def _read_json(url: str) -> dict[str, Any]:
    with urlopen(url, timeout=5) as response:
        payload = response.read().decode("utf-8")
    parsed = json.loads(payload)
    if not isinstance(parsed, dict):
        msg = f"Expected object response from {url}"
        raise ValueError(msg)
    return parsed


def _model_names(tags_payload: dict[str, Any]) -> set[str]:
    models = tags_payload.get("models", [])
    if not isinstance(models, list):
        return set()

    names: set[str] = set()
    for model in models:
        if not isinstance(model, dict):
            continue
        name = model.get("name")
        if isinstance(name, str):
            names.add(name)
            names.add(name.removesuffix(":latest"))
    return names


def _check_ollama(settings: Settings) -> list[CheckResult]:
    base_url = settings.ollama_base_url.rstrip("/") + "/"
    try:
        version_payload = _read_json(urljoin(base_url, "api/version"))
        version = version_payload.get("version", "unknown")
        tags_payload = _read_json(urljoin(base_url, "api/tags"))
        names = _model_names(tags_payload)
    except (TimeoutError, URLError, OSError, ValueError, json.JSONDecodeError) as exc:
        return [
            CheckResult("ollama service", "FAIL", str(exc)),
            CheckResult("ollama model", "FAIL", "skipped because Ollama is unreachable"),
        ]

    model_ok = settings.ollama_model in names
    return [
        CheckResult("ollama service", "OK", f"reachable, version={version}"),
        CheckResult(
            "ollama model",
            "OK" if model_ok else "FAIL",
            f"{settings.ollama_model} is available"
            if model_ok
            else f"{settings.ollama_model} not found in {sorted(names)}",
        ),
    ]


def run_checks(settings: Settings) -> list[CheckResult]:
    """Run setup checks without printing or calling paid model APIs."""

    results = [
        CheckResult(
            "settings",
            "OK",
            (
                f"provider={settings.model_provider}, ollama_model={settings.ollama_model}, "
                f"groq_model={settings.groq_model}, langsmith_project={settings.langsmith_project}"
            ),
        ),
        CheckResult(
            "python package imports",
            "OK" if find_spec("deepagents") is not None else "FAIL",
            "deepagents installed" if find_spec("deepagents") is not None else "missing deepagents",
        ),
        CheckResult(
            "uv",
            "OK" if shutil.which("uv") is not None else "WARN",
            shutil.which("uv") or "uv not found on PATH",
        ),
    ]

    if settings.model_provider == "ollama":
        results.extend(_check_ollama(settings))
    else:
        results.append(
            CheckResult(
                "groq key",
                "OK" if settings.groq_api_key else "FAIL",
                "configured" if settings.groq_api_key else "missing GROQ_API_KEY",
            )
        )

    results.extend(
        [
            CheckResult(
                "langsmith sandbox",
                "WARN" if settings.langsmith_api_key else "WARN",
                "API key configured; sandbox creation must be verified with deepagents-m2 sandbox"
                if settings.langsmith_api_key
                else "missing LANGSMITH_API_KEY; Module 2 sandbox demos will be skipped",
            ),
            CheckResult(
                "node",
                "OK" if shutil.which("node") is not None else "WARN",
                shutil.which("node") or "node not found; some MCP flows may be unavailable",
            ),
            CheckResult(
                "npx",
                "OK" if shutil.which("npx") is not None else "WARN",
                shutil.which("npx") or "npx not found; some MCP flows may be unavailable",
            ),
        ]
    )
    return results


def main() -> int:
    """CLI entry point."""

    settings = Settings()
    results = run_checks(settings)

    for result in results:
        print(f"[{result.status}] {result.name}: {result.detail}")

    selected_provider_failures = [
        result
        for result in results
        if result.status == "FAIL"
        and (
            result.name.startswith(settings.model_provider)
            or result.name in {"python package imports", "groq key"}
            or result.name.startswith("ollama")
        )
    ]
    return 1 if selected_provider_failures else 0


if __name__ == "__main__":
    sys.exit(main())

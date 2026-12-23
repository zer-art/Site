"""Local AI tool-calling CLI for resume & cover-letter creation.

Works with any OpenAI-compatible local endpoint (Ollama, LM Studio, vLLM, llama.cpp).
Defaults to Ollama at http://localhost:11434/v1 using Python stdlib (no extra packages).

Examples:
    python resume-tool/agent.py "List my resumes"
    python resume-tool/agent.py "Create a resume called backend_ai with AIVOX and Railflow and build the PDF"
    python resume-tool/agent.py --model qwen2.5:7b
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

TOOL_DIR = Path(__file__).resolve().parent
if str(TOOL_DIR) not in sys.path:
    sys.path.insert(0, str(TOOL_DIR))

from tools import TOOL_SCHEMAS, call_tool  # noqa: E402

DEFAULT_BASE_URL = "http://localhost:11434/v1"
SYSTEM_PROMPT = """You are a precise resume-building assistant managing YAML data and PDF builds.
Rules:
1. Always call `get_profile_overview` before creating or editing a resume so you use exact names for projects, versions, open source IDs (`org/repo #number`), skills, and certifications.
2. Never invent metrics, employers, degrees, projects, or URLs that are not in the profile or given by the user.
3. Aim for 1-page resumes (usually 2-3 strong projects, 2-3 open source PRs, focused skills).
4. After calling `upsert_resume`, call `build_resume` to verify it compiles cleanly to 1 page, and report the output path and fit status clearly.
5. Only call `publish_public_resume` when the user explicitly asks to update the public website resume.
"""


def _http_json(
    url: str,
    payload: dict[str, Any] | None = None,
    api_key: str = "ollama",
    timeout: int = 180,
) -> dict[str, Any]:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _detect_model(base_url: str, api_key: str) -> str | None:
    try:
        resp = _http_json(f"{base_url}/models", payload=None, api_key=api_key, timeout=5)
        models = resp.get("data") or []
        if models:
            return models[0].get("id")
    except Exception:
        return None
    return None


def _parse_tool_args(raw_args: Any) -> dict[str, Any]:
    if isinstance(raw_args, dict):
        return raw_args
    if not raw_args:
        return {}
    return json.loads(str(raw_args))


def run_turn(
    messages: list[dict[str, Any]],
    base_url: str,
    model: str,
    api_key: str,
    max_steps: int = 10,
) -> str:
    """Execute one user request with bounded local AI tool calling."""
    endpoint = f"{base_url}/chat/completions"

    for _ in range(max_steps):
        response = _http_json(
            endpoint,
            payload={
                "model": model,
                "messages": messages,
                "tools": TOOL_SCHEMAS,
                "tool_choice": "auto",
                "temperature": 0.2,
            },
            api_key=api_key,
        )
        choice = (response.get("choices") or [{}])[0]
        message = choice.get("message") or {}
        tool_calls = message.get("tool_calls") or []

        if not tool_calls:
            content = (message.get("content") or "").strip()
            messages.append({"role": "assistant", "content": content})
            return content

        messages.append(
            {
                "role": "assistant",
                "content": message.get("content") or "",
                "tool_calls": tool_calls,
            }
        )

        for tc in tool_calls:
            fn_info = tc.get("function") or {}
            fn_name = fn_info.get("name", "")
            tc_id = tc.get("id", fn_name)
            try:
                fn_args = _parse_tool_args(fn_info.get("arguments"))
            except json.JSONDecodeError as exc:
                result = {"ok": False, "error": f"Invalid JSON tool arguments: {exc}"}
            else:
                print(f"  [tool] {fn_name}({json.dumps(fn_args, ensure_ascii=False)})")
                result = call_tool(fn_name, fn_args)

            status = "ok" if result.get("ok", True) else "error"
            print(f"  [result:{status}] {fn_name}")
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc_id,
                    "name": fn_name,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )

    return "Reached maximum tool-calling steps. Check the tool output above and retry if needed."


def main() -> int:
    parser = argparse.ArgumentParser(description="Local AI tool-calling runner for resume creation.")
    parser.add_argument("prompt", nargs="*", help="One-shot instruction. Leave empty for interactive mode.")
    parser.add_argument(
        "--base-url",
        default=os.environ.get("LOCAL_AI_URL", DEFAULT_BASE_URL),
        help="OpenAI-compatible base URL (default: http://localhost:11434/v1).",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("LOCAL_AI_MODEL"),
        help="Model name (e.g. qwen2.5:7b, llama3.1:8b). Auto-detected if omitted.",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("LOCAL_AI_API_KEY", "ollama"),
        help="Optional API key (default: ollama).",
    )
    parser.add_argument("--max-steps", type=int, default=10, help="Max tool-call rounds per turn.")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    model = args.model or _detect_model(base_url, args.api_key)
    if not model:
        print(
            f"Error: Could not reach a local AI server at {base_url} or no models found.\n"
            "Start Ollama (`ollama serve` and e.g. `ollama pull qwen2.5:7b`) or pass --base-url / --model.",
            file=sys.stderr,
        )
        return 1

    messages: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    one_shot = " ".join(args.prompt).strip()

    try:
        if one_shot:
            messages.append({"role": "user", "content": one_shot})
            reply = run_turn(messages, base_url, model, args.api_key, max_steps=args.max_steps)
            print(reply)
            return 0

        print(f"Local Resume Agent connected to {base_url} ({model}). Type 'exit' to quit.")
        while True:
            try:
                user_text = input("\nYou: ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not user_text or user_text.lower() in ("exit", "quit", "q"):
                break
            messages.append({"role": "user", "content": user_text})
            reply = run_turn(messages, base_url, model, args.api_key, max_steps=args.max_steps)
            print(f"\nAssistant: {reply}")
        return 0
    except urllib.error.URLError as exc:
        print(f"Error connecting to local AI at {base_url}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

"""
Demo CLIP1 (Responses API) - Typed Streaming, Tools, File/Web Search, Caching

Features:
1) Streaming with strict JSON Schema (Structured Outputs)
2) Function tools with local execution + JSONL logging
3) File search over a vector store with inline citations
4) Web search toggle with citations
5) Prompt caching A/B (same request twice; show latency deltas)
"""

import os, json, time, uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional

from dotenv import load_dotenv
from openai import OpenAI
from tabulate import tabulate
from jsonschema import validate as js_validate, ValidationError


# ---------------------------
# Config & helpers
# ---------------------------
LOG = Path("logs/requests.jsonl")
DATA = Path("data")
DATA.mkdir(exist_ok=True, parents=True)
LOG.parent.mkdir(exist_ok=True, parents=True)

KB_ARTICLES = {
    "streaming": "https://docs.openai.com/api/streaming",
    "prompt caching": "https://docs.openai.com/api/caching",
    "responses api": "https://docs.openai.com/api/responses",
    "function calling": "https://docs.openai.com/api/function-calling",
    "tools": "https://docs.openai.com/api/tools",
}

LONG_SYSTEM = """You are an enterprise answering service.
Follow these rules:
- Cite sources or KB links when available.
- Be concise and structured.
- Prefer file_search snippets over web when both exist.
"""

SCHEMA = {
    "name": "AnswerWithCitations",
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "answer":     {"type": "string"},
            "citations":  {"type": "array", "items": {"type": "string"}},
            "confidence": {"type": "number", "minimum": 0, "maximum": 1}
        },
        "required": ["answer", "citations", "confidence"]
    },
    "strict": True
}

def now_ms() -> int:
    return int(time.time() * 1000)

def _to_jsonable(obj):
    # primitives
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    # lists / tuples
    if isinstance(obj, (list, tuple)):
        return [_to_jsonable(x) for x in obj]
    # dicts
    if isinstance(obj, dict):
        return {k: _to_jsonable(v) for k, v in obj.items()}
    # pydantic BaseModel (OpenAI SDK uses these)
    if hasattr(obj, "model_dump"):
        try:
            return _to_jsonable(obj.model_dump())
        except Exception:
            pass
    # dataclasses or objects with __dict__
    if hasattr(obj, "__dict__"):
        try:
            return _to_jsonable(vars(obj))
        except Exception:
            pass
    # last resort: string
    return str(obj)

def log_event(event_data: Dict[str, Any], log_file: str = "logs/requests.jsonl") -> None:
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    if "timestamp" not in event_data:
        event_data["timestamp"] = now_ms()
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(_to_jsonable(event_data)) + "\n")

def validate_local(schema_obj: dict, payload: dict):
    # Convert our Responses JSON Schema wrapper to a plain schema if needed
    core = schema_obj.get("schema", schema_obj)
    js_validate(instance=payload, schema=core)

# ---------------------------
# Local tool implementation
# ---------------------------
def lookup_kb_article(topic: str) -> str:
    return KB_ARTICLES.get(topic.lower(), f"https://docs.openai.com/api/search?q={topic}")

TOOLS = [
    {
        "type": "function",
        "name": "lookup_kb_article",  # <-- top-level
        "description": "Return a URL to an internal/external KB page for a given topic.",
        "parameters": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "Short topic name, e.g., 'streaming', 'prompt caching', 'responses api'"
                }
            },
            "required": ["topic"],
            "additionalProperties": False
        }
    }
]


# ---------------------------
# 1) Typed + Streaming (Structured Outputs)
# ---------------------------
def ask_typed(question: str, client: OpenAI) -> Dict[str, Any]:
    """
    Cross-version compatible approach:
    A) Stream the answer (UX)
    B) Try server-side schema via response_format
    C) If not supported, enforce schema locally with jsonschema (and one retry)
    """
    print(f"\n🤔 Question: {question}")

    # ---------- A) Streaming (no schema during stream) ----------
    print("🔄 Streaming (compat mode; no schema during stream)…")
    try:
        with client.responses.stream(
            model="gpt-4o-mini",
            input=[
                {"role": "system", "content": LONG_SYSTEM},
                {"role": "user",   "content": question},
            ],
        ) as stream:
            for event in stream:
                if getattr(event, "type", "") == "response.output_text.delta":
                    print(event.delta, end="", flush=True)
            _ = stream.get_final_response()
    except Exception as _e:
        # If stream isn't supported, we silently skip live tokens
        print("\nℹ️ Streaming not available in this SDK build; continuing.")

    # ---------- B) Try server-side schema ----------
    try:
        print("\n✅ Fetching schema‑validated object (server‑side)…")
        final = client.responses.create(
            model="gpt-4o-mini",
            input=[
                {"role": "system", "content": LONG_SYSTEM},
                {"role": "user",   "content": question},
            ],
            response_format={"type": "json_schema", "json_schema": SCHEMA},
        )
        typed = final.output_parsed
        print("\n📋 Parsed output (schema‑validated server‑side):")
        print(json.dumps(typed, indent=2))
        log_event({"event":"ask_typed_server_schema","question":question,"output":typed,"usage":getattr(final,"usage",None)})
        return typed
    except TypeError:
        # This SDK doesn't support response_format on create()
        print("ℹ️ SDK create() doesn’t accept response_format; falling back to local validation.")
    except Exception as e:
        print(f"ℹ️ Server-side schema attempt failed: {e}. Falling back to local validation.")

    # ---------- C) Local schema enforcement (portable) ----------
    system_prompt = (
        "Return ONLY a compact JSON object with exactly these fields and types:\n"
        "{answer: string, citations: array of strings, confidence: number in [0,1]}.\n"
        "No markdown, no prose, no extra keys."
    )

    def ask_plain() -> str:
        r = client.responses.create(
            model="gpt-4o-mini",
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": question},
            ]
        )
        return r.output_text.strip()

    raw = ask_plain()
    try:
        typed = json.loads(raw)
        validate_local(SCHEMA, typed)
    except (json.JSONDecodeError, ValidationError) as err:
        # One corrective retry with explicit error feedback
        correction = f"The previous JSON failed validation ({type(err).__name__}: {err}). " \
                     "Return ONLY valid JSON matching {answer:string, citations:string[], confidence:number in [0,1]}. No extra keys."
        r2 = client.responses.create(
            model="gpt-4o-mini",
            input=[
                {"role":"system","content": system_prompt},
                {"role":"user","content": question},
                {"role":"user","content": correction},
            ]
        )
        raw = r2.output_text.strip()
        typed = json.loads(raw)  # will raise if still bad
        validate_local(SCHEMA, typed)

    print("\n📋 Parsed output (schema‑validated locally):")
    print(json.dumps(typed, indent=2))

    log_event({
        "event": "ask_typed_local_schema",
        "question": question,
        "raw": raw,
        "output": typed
    })
    return typed



# ---------------------------
# 2) Function tools (decision + local execution + continuation)
# ---------------------------
def answer_with_tool(question: str, client: OpenAI) -> str:
    print(f"\n🤔 Question: {question}")
    print("🛠️ Tool calling flow (compat)...")
    run_id = str(uuid.uuid4())
    t0 = now_ms()

    # Step 1: let the model decide if it needs the tool
    first = client.responses.create(
        model="gpt-4o-mini",
        input=question,
        tools=TOOLS,          # TOOLS has top-level name/parameters
        tool_choice="auto",
    )

    # Collect any tool calls
    tool_calls = []
    for item in first.output:
        if getattr(item, "type", "") == "function_call":
            name = getattr(item, "name", "")
            raw_args = getattr(item, "arguments", {}) or {}

            # Parse args if they came as a JSON string
            if isinstance(raw_args, str):
                try:
                    args = json.loads(raw_args)
                except json.JSONDecodeError:
                    args = {"_raw": raw_args}
            else:
                args = raw_args

            tool_calls.append({"id": item.id, "name": name, "args": args})
            log_event({"event": "tool_call", "run_id": run_id, "tool": name, "args_raw": raw_args, "args_parsed": args})

    # Step 2: execute locally & build a compact summary we can feed back
    tool_results_summary = []
    for call in tool_calls:
        if call["name"] == "lookup_kb_article":
            topic = (call["args"] or {}).get("topic", "")
            url = lookup_kb_article(topic)
            tool_results_summary.append({
                "tool_call_id": call["id"],
                "tool": call["name"],
                "args": call["args"],
                "result": {"url": url}
            })

    # Step 3: continuation that works on every SDK version:
    # inject the tool results as context in the next create() call
    if tool_results_summary:
        continuation_input = [
            {"role": "system",
             "content": "You have access to tool results injected below. Use them faithfully. Cite provided URLs."},
            {"role": "user", "content": question},
            {"role": "assistant",
             "content": "Tool results:\n" + json.dumps(tool_results_summary, indent=2)}
        ]

        final = client.responses.create(
            model="gpt-4o-mini",
            input=continuation_input,
            # We avoid 'tool_outputs' (not supported in this SDK build)
            # and 'previous_response_id' (not necessary with injected context).
        )
    else:
        # No tools requested; return the first answer
        final = first

    answer = final.output_text
    print("\n📋 Final Answer:")
    print(answer)

    log_event({
        "event": "answer_with_tool_compat",
        "run_id": run_id,
        "question": question,
        "tool_results_summary": tool_results_summary,
        "answer": answer,
        "elapsed_ms": now_ms() - t0
    })
    return answer




# ---------------------------
# 3) Vector store + file_search with inline citations
# ---------------------------
def prepare_vector_store(client: OpenAI) -> str:
    """
    Create a vector store, upload kb.md, and verify via a post-upload list()
    for broad SDK compatibility (no reliance on batch.file_ids).
    """
    print("📚 Preparing vector store...")
    t0 = now_ms()

    # Ensure we have a small KB file
    DATA.mkdir(exist_ok=True, parents=True)
    kb_file = DATA / "kb.md"
    if not kb_file.exists():
        kb_file.write_text(
            "# Internal FAQ\n\n"
            "## Prompt caching\nPlace long, stable instructions first; vary user input last.\n\n"
            "## Streaming\nStream when UX matters; cost is the same as non‑streaming.\n",
            encoding="utf-8"
        )

    # 1) Create store
    vs = client.vector_stores.create(name="clip1-demo-store")
    print(f"✅ Created vector store: {vs.id}")

    # 2) Upload file(s) and wait until indexed
    with open(kb_file, "rb") as f:
        batch = client.vector_stores.file_batches.upload_and_poll(
            vector_store_id=vs.id,
            files=[f],
        )

    # 3) Portable verification: list files from the store (works across SDK shapes)
    listed = client.vector_stores.files.list(vector_store_id=vs.id)
    try:
        file_ids = [fi.id for fi in getattr(listed, "data", [])]
    except Exception:
        # Fallback: robust introspection for odd SDKs
        dumped = getattr(listed, "model_dump", lambda: {})()
        file_ids = [x.get("id") for x in dumped.get("data", []) if isinstance(x, dict)]

    print(f"📄 Files in store: {file_ids or '—'}")

    log_event({
        "event": "vector_store_ready",
        "vector_store_id": vs.id,
        "upload_batch": getattr(batch, "status", None),  # usually 'completed'
        "file_ids": file_ids,
        "elapsed_ms": now_ms() - t0
    })
    return vs.id

def _extract_citations(resp) -> List[str]:
    cites = []

    # 1) Try message content annotations
    for out in getattr(resp, "output", []) or []:
        if getattr(out, "type", "") == "message":
            for c in getattr(out, "content", []) or []:
                for a in getattr(c, "annotations", []) or []:
                    if getattr(a, "type", "") == "file_citation":
                        title = getattr(a, "title", "file")
                        page = getattr(a, "page", None)
                        cites.append(f"{title}" + (f" p{page}" if page else ""))
                    elif getattr(a, "type", "") == "url_citation":
                        cites.append(getattr(a, "url", ""))

    # 2) Some SDKs expose a flat annotations list
    for a in getattr(resp, "output_text_annotations", []) or []:
        if getattr(a, "type", "") == "file_citation":
            cites.append(getattr(a, "title", "file"))
        elif getattr(a, "type", "") == "url_citation":
            cites.append(getattr(a, "url", ""))

    # 3) Last‑ditch: look inside model_dump
    try:
        dumped = resp.model_dump()
        # Walk a few common paths
        for msg in dumped.get("output", []):
            for content in msg.get("content", []):
                for a in content.get("annotations", []):
                    if a.get("type") == "file_citation":
                        t = a.get("title", "file")
                        p = a.get("page")
                        cites.append(f"{t}" + (f" p{p}" if p else ""))
                    elif a.get("type") == "url_citation":
                        cites.append(a.get("url", ""))
    except Exception:
        pass

    # Clean empties/dupes
    return [c for c in dict.fromkeys(cites) if c]

def ask_with_file_search(vstore_id: str, question: str, client: OpenAI) -> str:
    print(f"\n🤔 Question: {question}")
    print("📂 Using file_search over vector store…")

    resp = client.responses.create(
        model="gpt-4o",
        input=question,
        tools=[{"type": "file_search", "vector_store_ids": [vstore_id]}],
    )

    answer = resp.output_text
    citations = _extract_citations(resp)

    print("\n📋 Answer:")
    print(answer)
    if citations:
        print("\n🔗 Citations:", citations)

    log_event({
        "event": "file_search_answer",
        "vector_store_id": vstore_id,
        "question": question,
        "answer": answer,
        "citations": citations,
        "usage": getattr(resp, "usage", None)
    })
    return answer


# ---------------------------
# 4) Web search toggle
# ---------------------------
def ask_with_web_search(question: str, client: OpenAI) -> str:
    print(f"\n🤔 Question: {question}")
    print("🌐 Using web_search…")

    resp = client.responses.create(
        model="gpt-4o",
        input=question,
        tools=[{"type": "web_search"}],
    )

    answer = resp.output_text
    print("\n📋 Web answer:")
    print(answer)

    log_event({
        "event": "web_search_answer",
        "question": question,
        "answer": answer,
        "usage": getattr(resp, "usage", None)
    })
    return answer

# ---------------------------
# 5) Prompt caching A/B (same request twice)
# ---------------------------
def cached_roundtrip(question: str, client: OpenAI) -> None:
    def once():
        t0 = time.time()
        r = client.responses.create(
            model="gpt-4o",
            input=[
                {"role": "system", "content": LONG_SYSTEM},
                {"role": "user",   "content": question},
            ]
        )
        return time.time() - t0, r

    t1, r1 = once()
    t2, r2 = once()

    table = [
        ["call #1", f"{t1:.3f}s", getattr(r1, "usage", None)],
        ["call #2 (cached prefix)", f"{t2:.3f}s", getattr(r2, "usage", None)],
    ]
    print("\n📊 Caching A/B:")
    print(tabulate(table, headers=["run", "latency", "usage"]))

    log_event({
        "event": "cache_ab",
        "latency_s": [t1, t2],
        "usage_1": getattr(r1, "usage", None),
        "usage_2": getattr(r2, "usage", None),
    })

# ---------------------------
# Main
# ---------------------------
if __name__ == "__main__":
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Set OPENAI_API_KEY in .env")
    client = OpenAI(api_key=api_key)

    print("🚀 Demo (Responses API) starting…")

    # 1) Typed + streaming
    ask_typed("In one or two sentences: why does structured output beat JSON mode? Include two placeholder citations and confidence 0.8.", client)

    # 2) Tools
    answer_with_tool("Give me a brief explanation of prompt caching and link to a KB page.", client)

    # 3) File search
    vs_id = prepare_vector_store(client)
    ask_with_file_search(vs_id, "According to our KB, when should I use streaming and prompt caching?", client)

    # 4) Web search
    ask_with_web_search("What is the OpenAI Responses API and why is it the successor to Chat Completions? Cite sources.", client)

    # 5) Caching A/B
    cached_roundtrip("Explain when to enable web_search vs. file_search.", client)

    print("\n✅ Done. Check logs/requests.jsonl for recorded events.")

import argparse
import asyncio
import configparser
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVOLUCAO = Path(__file__).resolve().parent
QUESTIONS = EVOLUCAO / "perguntas-origin-RAGAS.json"
WORK = ROOT / ".worktrees" / "evolucao"
PYTHON = ROOT / ".venv" / "bin" / "python"
PRELIM_ID = "q002"

VERSIONS = [
    {
        "id": "93e06036",
        "kind": "baseline",
        "cwd": WORK / "01-baseline-93e06036",
        "main_args": [],
        "model": "ollama qwen2.5:7b",
        "chunking": "paragraph",
        "provider": "ollama",
    },
    {
        "id": "23bb8bbb",
        "kind": "context-string",
        "cwd": WORK / "02-qwen-thinking-23bb8bbb" / "backend",
        "main_args": [],
        "model": "ollama qwen3.5:9b",
        "chunking": "paragraph",
        "provider": "ollama",
    },
    {
        "id": "c40cb620",
        "kind": "context-string",
        "cwd": WORK / "03-gemini-c40cb620" / "backend",
        "main_args": ["--provider", "gemini"],
        "model": "gemini-3.6-flash",
        "chunking": "paragraph",
        "provider": "gemini",
    },
    {
        "id": "dd949d01",
        "kind": "context-string",
        "cwd": WORK / "04-chunking-dd949d01" / "backend",
        "main_args": ["--provider", "gemini", "--chunking", "window"],
        "model": "gemini-3.6-flash",
        "chunking": "window",
        "provider": "gemini",
    },
    {
        "id": "f01b0917",
        "kind": "chunks",
        "cwd": WORK / "05-thinking-1000-f01b0917" / "backend",
        "main_args": ["--provider", "gemini", "--chunking", "window"],
        "model": "gemini-3.6-flash",
        "chunking": "window",
        "provider": "gemini",
    },
    {
        "id": "af481ee5",
        "kind": "chunks",
        "cwd": WORK / "06-final-af481ee5" / "backend",
        "main_args": ["--provider", "gemini", "--chunking", "window"],
        "model": "gemini-3.6-flash",
        "chunking": "window",
        "provider": "gemini",
    },
]


def now():
    return datetime.now(timezone.utc).isoformat()


def load_cases():
    return json.loads(QUESTIONS.read_text(encoding="utf-8"))


def env_with_key():
    env = os.environ.copy()
    path = ROOT / "backend" / ".env"
    key = None
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("GEMINI_API_KEY="):
            key = stripped.split("=", 1)[1].strip().strip('"').strip("'")
    if not key:
        raise SystemExit("GEMINI_API_KEY ausente em backend/.env")
    env["GEMINI_API_KEY"] = key
    env["PYTHONUNBUFFERED"] = "1"
    return env, key


def redact(text, key):
    if not text:
        return text
    if key:
        text = text.replace(key, "[redacted]")
    return text


def report_path(phase, version_id):
    directory = EVOLUCAO / "execucao" / phase
    directory.mkdir(parents=True, exist_ok=True)
    return directory / f"{version_id}.json"


def load_report(path, version, phase):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "version": version["id"],
        "phase": phase,
        "kind": version["kind"],
        "provider": version["provider"],
        "model": version["model"],
        "chunking": version["chunking"],
        "main_args": version["main_args"],
        "worktree": str(version["cwd"]),
        "testset": str(QUESTIONS),
        "results": [],
    }


def write_report(path, report):
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


def answer_text(answer):
    if isinstance(answer, dict):
        message = answer.get("message", answer)
        if isinstance(message, dict) and "content" in message:
            return message.get("content") or ""
    return "" if answer is None else str(answer)


def run_worker(version, question, output, log_path, env, key):
    command = [
        str(PYTHON),
        str(EVOLUCAO / "run_evolucao.py"),
        "--worker",
        "--kind",
        version["kind"],
        "--cwd",
        str(version["cwd"]),
        "--question",
        question,
        "--output",
        str(output),
        "--main-args-json",
        json.dumps(version["main_args"]),
    ]
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("w", encoding="utf-8") as log:
        completed = subprocess.run(command, cwd=version["cwd"], env=env, stdout=log, stderr=subprocess.STDOUT, text=True)
    log_text = redact(log_path.read_text(encoding="utf-8", errors="replace"), key)
    log_path.write_text(log_text, encoding="utf-8")
    return completed.returncode, log_text


def run_baseline(version, question, output, log_path, env, key):
    env = env.copy()
    compat = str(EVOLUCAO / "baseline_compat")
    previous = env.get("PYTHONPATH")
    env["PYTHONPATH"] = compat if not previous else compat + os.pathsep + previous
    log_path.parent.mkdir(parents=True, exist_ok=True)
    completed = subprocess.run(
        [str(PYTHON), "app.py"],
        cwd=version["cwd"],
        env=env,
        input=question + "\n/sair\n",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    raw = redact(completed.stdout or "", key)
    log_path.write_text(raw, encoding="utf-8")
    if completed.returncode != 0:
        payload = {"ok": False, "error": f"app.py saiu com código {completed.returncode}", "log": str(log_path)}
        output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return completed.returncode, raw
    plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
    context_status = "unavailable"
    response = ""
    if "Conversa Geral" in plain:
        context_status = "empty"
        match = re.search(r"Conversa Geral\)?\s*>\s*(.*?)\n-{10,}", plain, re.S)
        response = match.group(1).strip() if match else ""
    else:
        match = re.search(r"Resposta Final\)?\s*>\s*(.*?)\n-{10,}", plain, re.S)
        response = match.group(1).strip() if match else ""
    if not response:
        payload = {"ok": False, "error": "Não foi possível separar a resposta final no stdout.", "log": str(log_path)}
    else:
        payload = {
            "ok": True,
            "response": response,
            "retrieved_contexts": None,
            "context_status": context_status,
            "sources": None,
            "context_granularity": "unavailable" if context_status == "unavailable" else "empty",
        }
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if payload["ok"] else 1, raw


def daily_quota(error):
    text = (error or "").lower()
    return "free_tier" in text or "per day" in text or "requests per day" in text


def temporary(error):
    if daily_quota(error):
        return False
    text = (error or "").lower()
    markers = ("429", "timeout", "timed out", "rate", "503", "502", "500", "unavailable", "connection", "reset", "temporarily", "exhausted", "quota", "deadline")
    return any(marker in text for marker in markers)


def ask_once(version, case, phase, env, key):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    inbox = EVOLUCAO / "execucao" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    output = inbox / f"{phase}-{version['id']}-{case['id']}-{stamp}.json"
    log_path = EVOLUCAO / "execucao" / "logs" / phase / f"{version['id']}-{case['id']}-{stamp}.log"
    started = now()
    if version["kind"] == "baseline":
        code, log_text = run_baseline(version, case["question"], output, log_path, env, key)
    else:
        code, log_text = run_worker(version, case["question"], output, log_path, env, key)
    finished = now()
    if not output.exists():
        return {
            "id": case["id"],
            "question": case["question"],
            "category": case["category"],
            "status": "error",
            "error": "O worker não gravou resultado.",
            "response": None,
            "retrieved_contexts": None,
            "context_status": "not_captured",
            "attempts": 1,
            "started_at": started,
            "finished_at": finished,
            "log": str(log_path),
            "worker_code": code,
        }
    payload = json.loads(output.read_text(encoding="utf-8"))
    result = {
        "id": case["id"],
        "question": case["question"],
        "category": case["category"],
        "started_at": started,
        "finished_at": finished,
        "log": str(log_path),
        "worker_code": code,
    }
    if payload.get("ok"):
        result.update(
            status="ok",
            error=None,
            response=payload.get("response") or "",
            retrieved_contexts=payload.get("retrieved_contexts"),
            context_status=payload.get("context_status"),
            sources=payload.get("sources"),
            context_granularity=payload.get("context_granularity"),
        )
    else:
        result.update(
            status="error",
            error=redact(payload.get("error") or log_text[-2000:], key),
            response=None,
            retrieved_contexts=None,
            context_status="not_captured",
        )
    return result


def run_case(version, case, phase, env, key):
    attempts = []
    for attempt in range(1, 4):
        result = ask_once(version, case, phase, env, key)
        result["attempts"] = attempt
        attempts.append({"attempt": attempt, "status": result["status"], "error": result.get("error")})
        if result["status"] == "ok":
            result["attempt_log"] = attempts
            return result
        if attempt == 3 or not temporary(result.get("error")):
            result["attempt_log"] = attempts
            result["attempts"] = attempt
            return result
        time.sleep(20 * attempt)
    return result


def run_phase(phase, only_version=None):
    env, key = env_with_key()
    cases = load_cases()
    if phase == "preliminar":
        cases = [case for case in cases if case["id"] == PRELIM_ID]
    for version in VERSIONS:
        if only_version and version["id"] != only_version:
            continue
        path = report_path(phase, version["id"])
        report = load_report(path, version, phase)
        done = {item["id"] for item in report["results"] if item.get("status") == "ok"}
        for case in cases:
            if case["id"] in done:
                print(f"{version['id']} {case['id']}: já salvo", flush=True)
                continue
            print(f"{version['id']} {case['id']}: iniciando", flush=True)
            result = run_case(version, case, phase, env, key)
            report["results"] = [item for item in report["results"] if item.get("id") != case["id"]]
            report["results"].append(result)
            write_report(path, report)
            print(f"{version['id']} {case['id']}: {result['status']}", flush=True)
            if daily_quota(result.get("error")):
                print("cota diária esgotada; parando sem repetir as perguntas restantes", flush=True)
                raise SystemExit(3)


def worker_context_string(question):
    import main

    item = main.ChatRequest(
        messages=[main.ChatMessage(sender="user", content=question)],
        sources=[],
        context="",
    )
    result = asyncio.run(main.process_message(item))
    if not isinstance(result, dict) or "answer" not in result:
        raise RuntimeError("A rota devolveu um comando de conversa, não uma resposta.")
    context = result.get("context")
    if context is None:
        status = "not_captured"
        contexts = None
    elif str(context).strip() == "":
        status = "empty"
        contexts = []
    else:
        status = "captured"
        contexts = [context]
    return {
        "ok": True,
        "response": answer_text(result["answer"]),
        "retrieved_contexts": contexts,
        "context_status": status,
        "sources": result.get("sources"),
        "context_granularity": "joined_prompt_context",
    }


def worker_chunks(question):
    import main

    item = main.ChatRequest(messages=[main.ChatMessage(sender="user", content=question)])
    command, payload, chunks, new_chunks = main.prepare_chat(item)
    if command:
        raise RuntimeError("A rota devolveu um comando de conversa, não uma resposta.")
    contexts = [chunk["text"] for chunk in chunks]
    answer = main.providers.chat(payload, verbose=False, debug_model=False)
    finished = main.finish_chat(answer, chunks, new_chunks)
    return {
        "ok": True,
        "response": answer_text(finished["answer"]),
        "retrieved_contexts": contexts,
        "context_status": "empty" if contexts == [] else "captured",
        "sources": finished.get("sources"),
        "context_granularity": "prompt_chunks",
    }


def worker_main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--kind", required=True)
    parser.add_argument("--cwd", required=True)
    parser.add_argument("--question", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--main-args-json", default="[]")
    args = parser.parse_args()
    os.chdir(args.cwd)
    sys.path.insert(0, args.cwd)
    main_args = json.loads(args.main_args_json)
    if not isinstance(main_args, list) or any(not isinstance(item, str) for item in main_args):
        raise SystemExit("main-args-json deve ser uma lista de strings")
    sys.argv = ["main.py", *main_args]
    try:
        if args.kind == "context-string":
            payload = worker_context_string(args.question)
        elif args.kind == "chunks":
            payload = worker_chunks(args.question)
        else:
            raise RuntimeError(f"Tipo de worker desconhecido: {args.kind}")
    except Exception as error:
        payload = {"ok": False, "error": str(error)}
    Path(args.output).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    if not payload.get("ok"):
        raise SystemExit(1)


def main():
    if "--worker" in sys.argv:
        worker_main()
        return
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["preliminar", "lote"])
    parser.add_argument("--version", default=None)
    args = parser.parse_args()
    run_phase(args.phase, args.version)


if __name__ == "__main__":
    main()

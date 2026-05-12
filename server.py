#!/usr/bin/env python3
"""
MCP Server para sesiones de Microsoft Teams.
Implementación pura Python (sin librería mcp) sobre JSON-RPC 2.0 / stdio.
"""

import json
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

DATA_DIR = Path.home() / ".teams-mcp"
DB_PATH = DATA_DIR / "sessions.db"

# ---------------------------------------------------------------------------
# Base de datos
# ---------------------------------------------------------------------------

def init_db():
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS meetings (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            title        TEXT    NOT NULL,
            date         TEXT    DEFAULT '',
            participants TEXT    DEFAULT '',
            transcript   TEXT    DEFAULT '',
            chat         TEXT    DEFAULT '',
            summary      TEXT    DEFAULT '',
            created_at   TEXT    DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ---------------------------------------------------------------------------
# Utilidades VTT
# ---------------------------------------------------------------------------

def parse_vtt(content: str) -> str:
    """Convierte WebVTT a texto plano con formato 'Hablante: frase'."""
    lines = content.splitlines()
    result = []
    for line in lines:
        line = line.strip()
        if not line or line == "WEBVTT" or line.startswith("NOTE"):
            continue
        if re.match(r"^\d+$", line):
            continue
        if re.match(r"\d{2}:\d{2}:\d{2}.*-->", line):
            continue
        line = re.sub(r"<v ([^>]+)>", r"\1: ", line)
        line = re.sub(r"<[^>]+>", "", line)
        result.append(line)
    return "\n".join(result)


def load_transcript(args: dict) -> str:
    if path := args.get("transcript_path"):
        content = Path(path).read_text(encoding="utf-8")
        return parse_vtt(content) if path.endswith(".vtt") else content
    return args.get("transcript_text", "")


# ---------------------------------------------------------------------------
# Lógica de herramientas
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "import_meeting",
        "description": (
            "Importa una sesión de Teams. Acepta ruta a archivo .vtt de transcripción "
            "o texto directo, más chat y resumen opcionales."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Título o asunto de la reunión"},
                "date": {"type": "string", "description": "Fecha (ej: 2026-05-12)"},
                "participants": {"type": "string", "description": "Participantes separados por coma"},
                "transcript_path": {"type": "string", "description": "Ruta al archivo .vtt de Teams"},
                "transcript_text": {"type": "string", "description": "Texto de transcripción directo"},
                "chat_text": {"type": "string", "description": "Texto del chat de la reunión"},
                "summary_text": {"type": "string", "description": "Notas o resumen manual"},
            },
            "required": ["title"],
        },
    },
    {
        "name": "list_meetings",
        "description": "Lista todas las sesiones guardadas con ID, título y fecha.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_meeting",
        "description": "Obtiene el contenido completo (transcripción, chat, resumen) de una sesión por ID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "description": "ID de la reunión"},
            },
            "required": ["id"],
        },
    },
    {
        "name": "search_meetings",
        "description": "Busca texto en todas las sesiones. Devuelve fragmentos con contexto.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Texto o frase a buscar"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "update_meeting",
        "description": "Agrega o actualiza campos de una reunión existente (chat, transcripción, resumen).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "description": "ID de la reunión"},
                "transcript_path": {"type": "string"},
                "transcript_text": {"type": "string"},
                "chat_text": {"type": "string"},
                "summary_text": {"type": "string"},
                "participants": {"type": "string"},
                "date": {"type": "string"},
            },
            "required": ["id"],
        },
    },
    {
        "name": "delete_meeting",
        "description": "Elimina permanentemente una sesión guardada.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "description": "ID de la reunión a eliminar"},
            },
            "required": ["id"],
        },
    },
]


def handle_tool(name: str, arguments: dict) -> str:
    conn = get_conn()
    try:
        if name == "import_meeting":
            transcript = load_transcript(arguments)
            cursor = conn.execute(
                "INSERT INTO meetings (title, date, participants, transcript, chat, summary) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    arguments["title"],
                    arguments.get("date", ""),
                    arguments.get("participants", ""),
                    transcript,
                    arguments.get("chat_text", ""),
                    arguments.get("summary_text", ""),
                ),
            )
            conn.commit()
            return f"Reunión importada con ID {cursor.lastrowid}: '{arguments['title']}'"

        elif name == "list_meetings":
            rows = conn.execute(
                "SELECT id, title, date, participants, created_at FROM meetings ORDER BY id DESC"
            ).fetchall()
            if not rows:
                return "No hay sesiones guardadas aún."
            lines = ["# Sesiones de Teams\n"]
            for r in rows:
                lines.append(f"[{r['id']}] {r['title']}")
                if r["date"]:
                    lines.append(f"  Fecha: {r['date']}")
                if r["participants"]:
                    lines.append(f"  Participantes: {r['participants']}")
                lines.append(f"  Importado: {r['created_at']}\n")
            return "\n".join(lines)

        elif name == "get_meeting":
            row = conn.execute(
                "SELECT * FROM meetings WHERE id = ?", (arguments["id"],)
            ).fetchone()
            if not row:
                return f"No se encontró reunión con ID {arguments['id']}"
            parts = [
                f"# {row['title']}",
                f"Fecha: {row['date'] or '—'}",
                f"Participantes: {row['participants'] or '—'}",
                "",
            ]
            if row["summary"]:
                parts += ["## Resumen / Notas", row["summary"], ""]
            if row["transcript"]:
                parts += ["## Transcripción", row["transcript"], ""]
            if row["chat"]:
                parts += ["## Chat", row["chat"], ""]
            return "\n".join(parts)

        elif name == "search_meetings":
            query = arguments["query"].lower()
            rows = conn.execute(
                "SELECT id, title, transcript, chat, summary FROM meetings"
            ).fetchall()
            results = []
            for r in rows:
                for field_name, field in [
                    ("transcripción", r["transcript"]),
                    ("chat", r["chat"]),
                    ("resumen", r["summary"]),
                ]:
                    if field and query in field.lower():
                        idx = field.lower().index(query)
                        snippet = field[max(0, idx - 120) : idx + 250].strip()
                        results.append(
                            f"[ID {r['id']}] {r['title']} — en {field_name}:\n"
                            f"...{snippet}..."
                        )
            if not results:
                return f"Sin resultados para '{arguments['query']}'"
            return f"{len(results)} resultado(s) para '{arguments['query']}'\n\n" + "\n\n---\n\n".join(results)

        elif name == "update_meeting":
            meeting_id = arguments["id"]
            row = conn.execute(
                "SELECT id FROM meetings WHERE id = ?", (meeting_id,)
            ).fetchone()
            if not row:
                return f"No se encontró reunión con ID {meeting_id}"
            updates = {}
            new_transcript = load_transcript(arguments)
            if new_transcript:
                updates["transcript"] = new_transcript
            for src, col in [("chat_text", "chat"), ("summary_text", "summary"),
                              ("participants", "participants"), ("date", "date")]:
                if val := arguments.get(src):
                    updates[col] = val
            if not updates:
                return "No se proporcionó ningún campo para actualizar."
            set_clause = ", ".join(f"{k} = ?" for k in updates)
            conn.execute(
                f"UPDATE meetings SET {set_clause} WHERE id = ?",
                (*updates.values(), meeting_id),
            )
            conn.commit()
            return f"Reunión ID {meeting_id} actualizada ({', '.join(updates.keys())})"

        elif name == "delete_meeting":
            conn.execute("DELETE FROM meetings WHERE id = ?", (arguments["id"],))
            conn.commit()
            return f"Reunión ID {arguments['id']} eliminada."

        else:
            return f"Herramienta desconocida: {name}"

    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Protocolo MCP (JSON-RPC 2.0 sobre stdio)
# ---------------------------------------------------------------------------

def send(msg: dict):
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def respond(req_id: Any, result: Any):
    send({"jsonrpc": "2.0", "id": req_id, "result": result})


def error(req_id: Any, code: int, message: str):
    send({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})


def handle_message(msg: dict):
    method = msg.get("method", "")
    req_id = msg.get("id")
    params = msg.get("params", {})

    if method == "initialize":
        respond(req_id, {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "teams-sessions", "version": "1.0.0"},
        })

    elif method == "notifications/initialized":
        pass  # no response needed

    elif method == "tools/list":
        respond(req_id, {"tools": TOOLS})

    elif method == "tools/call":
        tool_name = params.get("name", "")
        arguments = params.get("arguments", {})
        try:
            result_text = handle_tool(tool_name, arguments)
            respond(req_id, {
                "content": [{"type": "text", "text": result_text}],
                "isError": False,
            })
        except Exception as exc:
            respond(req_id, {
                "content": [{"type": "text", "text": f"Error: {exc}"}],
                "isError": True,
            })

    elif method == "ping":
        respond(req_id, {})

    else:
        if req_id is not None:
            error(req_id, -32601, f"Method not found: {method}")


def main():
    init_db()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
            handle_message(msg)
        except json.JSONDecodeError as exc:
            error(None, -32700, f"Parse error: {exc}")
        except Exception as exc:
            error(None, -32603, f"Internal error: {exc}")


if __name__ == "__main__":
    main()

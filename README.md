# teams-mcp

[![CI](https://github.com/LDominguezIA/teams-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/LDominguezIA/teams-mcp/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green.svg)](LICENSE)

> Servidor MCP (Model Context Protocol) para importar, buscar y consultar sesiones de Microsoft Teams directamente desde Claude Code. Sin dependencias externas — Python puro sobre JSON-RPC 2.0.

## Características

- **Importar sesiones** — transcripciones `.vtt`, chat y resúmenes de reuniones
- **Parseo automático de VTT** — convierte el formato WebVTT de Teams a texto legible
- **Búsqueda full-text** — encuentra cualquier frase en todas las sesiones guardadas
- **Almacenamiento local** — base de datos SQLite en `~/.teams-mcp/sessions.db`
- **Sin dependencias externas** — solo Python 3.10+ de la instalación estándar
- **Integración nativa con Claude Code** — úsalo como herramienta desde cualquier conversación

## Herramientas MCP disponibles

| Herramienta | Descripción |
|---|---|
| `import_meeting` | Importa una sesión (ruta `.vtt`, texto directo, chat, resumen) |
| `list_meetings` | Lista todas las sesiones guardadas |
| `get_meeting` | Obtiene el contenido completo de una sesión por ID |
| `search_meetings` | Busca texto en todas las sesiones |
| `update_meeting` | Actualiza campos de una sesión existente |
| `delete_meeting` | Elimina una sesión permanentemente |

## Requisitos

- Python 3.10 o superior
- Claude Code CLI instalado

## Instalación

```bash
git clone https://github.com/LDominguezIA/teams-mcp.git
cd teams-mcp
```

Agrega la configuración en `~/.claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "teams-sessions": {
      "command": "python3",
      "args": ["/ruta/absoluta/teams-mcp/server.py"]
    }
  }
}
```

Reinicia Claude Code para activar el servidor.

## Uso

### Exportar desde Microsoft Teams

1. **Transcripción** — durante o después de la reunión: *Más opciones → Transcripción → Descargar (.vtt)*
2. **Chat** — selecciona los mensajes y copia el texto
3. **Resumen** — si tienes Teams Premium/Copilot, descarga las notas generadas

### Importar una sesión

Desde Claude Code:

```
Importa la reunión de hoy, el archivo está en ~/Downloads/transcript.vtt,
participaron Luis y Ana, fecha 2026-05-12
```

O con texto directo:

```
Importa esta transcripción: [pega el texto]
```

### Consultar sesiones guardadas

```
Lista todas mis reuniones de Teams
Busca todo lo que se habló sobre "presupuesto"
Extrae los action items de la reunión ID 3
Resume la reunión del 12 de mayo
```

## Desarrollo

```bash
git clone https://github.com/LDominguezIA/teams-mcp.git
cd teams-mcp

# Verificar sintaxis
python3 -m py_compile server.py

# Ejecutar smoke test
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1"}}}' \
  | python3 server.py
```

## Contribución

Ver [CONTRIBUTING.md](CONTRIBUTING.md).

## Changelog

Ver [CHANGELOG.md](CHANGELOG.md).

## Licencia

MIT — ver [LICENSE](LICENSE).

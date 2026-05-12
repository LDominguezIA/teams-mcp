# Changelog

Formato: [Keep a Changelog](https://keepachangelog.com/es/1.1.0/)
Versionado: [Semantic Versioning](https://semver.org/spec/v2.0.0.html)

## [Sin publicar]

### Añadido
### Cambiado
### Corregido
### Eliminado

## [1.0.0] — 2026-05-12

### Añadido
- Servidor MCP en Python puro (JSON-RPC 2.0 sobre stdio), sin dependencias externas
- Herramienta `import_meeting`: importa sesiones desde archivo `.vtt` o texto directo
- Herramienta `list_meetings`: lista todas las sesiones guardadas con ID, título y fecha
- Herramienta `get_meeting`: obtiene el contenido completo de una sesión por ID
- Herramienta `search_meetings`: búsqueda full-text con fragmentos de contexto
- Herramienta `update_meeting`: actualiza campos de sesiones existentes
- Herramienta `delete_meeting`: elimina sesiones permanentemente
- Parseo automático de formato WebVTT (`.vtt`) a texto plano con hablantes
- Almacenamiento local en SQLite (`~/.teams-mcp/sessions.db`)

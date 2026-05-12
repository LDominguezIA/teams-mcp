# Guía de Contribución

Gracias por tu interés en contribuir a **teams-mcp**. Este documento explica cómo participar en el proyecto.

## Código de conducta

Este proyecto sigue el [Contributor Covenant](CODE_OF_CONDUCT.md). Al participar, aceptas respetar sus términos.

## Cómo contribuir

### Reportar bugs

Usa el [template de bug](.github/ISSUE_TEMPLATE/bug_report.md). Incluye siempre:
- Versión de Python (`python3 --version`)
- Sistema operativo
- Pasos exactos para reproducir el problema
- Salida del servidor en modo verbose si aplica

### Proponer features

Usa el [template de feature](.github/ISSUE_TEMPLATE/feature_request.md). Describe el problema que resuelve antes de proponer la solución.

### Enviar código

1. Haz fork del repositorio
2. Crea una rama descriptiva:
   ```bash
   git checkout -b feat/nombre-feature
   # o
   git checkout -b fix/descripcion-bug
   ```
3. Escribe código limpio y sin dependencias externas cuando sea posible
4. Verifica la sintaxis:
   ```bash
   python3 -m py_compile server.py
   ```
5. Ejecuta el smoke test:
   ```bash
   echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1"}}}' \
     | python3 server.py
   ```
6. Actualiza `CHANGELOG.md` bajo `[Sin publicar]`
7. Abre un Pull Request usando el [template](.github/PULL_REQUEST_TEMPLATE.md)

## Convenciones de código

- Python 3.10+ con tipado explícito donde aporte claridad
- Sin dependencias de terceros salvo justificación fuerte
- Nombres de variables y comentarios en español o inglés (consistente con el archivo)
- Verifica con `ruff check .` si tienes ruff instalado: `pip install ruff`

## Proceso de revisión

Los PRs se revisan en un plazo de 2-3 días hábiles. Se puede pedir cambios antes del merge.

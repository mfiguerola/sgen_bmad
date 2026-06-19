# sgen_bmad

Repositorio base para trabajar con sGen sobre BMAD, con memoria persistente en Engram y una instalacion ligera de hooks para sincronizar contexto operativo.

## Que incluye

1. Orquestacion conceptual del flujo sGen/BMAD por fases.
2. Reglas operativas en `.devin/rules/`.
3. Persistencia de decisiones y continuidad con Engram.
4. Hooks Git para sincronizar commits, merges y rebases con Engram.

## Configuracion minima

La configuracion raiz del proyecto vive en `project-config.toml`.

```toml
[project]
key = "sgen_bmad"
mode = "greenfield"
```

`project-config.toml` es la fuente canonica para:

1. `project key`
2. `project mode`

No define el estado del workflow. El estado real del proyecto se deduce desde artefactos revisados en disco.

## Instalacion

1. Asegura que estas en la raiz del repositorio.
2. Ejecuta:

```sh
chmod +x ./install.sh
./install.sh
```

`install.sh` hace lo siguiente:

1. Lee `project-config.toml`.
2. Genera `.engram/config.json` con `project_name`.
3. Genera `.githooks/_engram.env` con la clave del proyecto.
4. Configura `git config core.hooksPath .githooks`.
5. Sincroniza las lineas derivadas en `.devin/rules/project.md`.

## Engram

Engram se usa como capa de continuidad, no como fuente de verdad del workflow.

Principios:

1. Guardar decisiones, bugs, patrones, descubrimientos y continuidad de sesion.
2. No usar Engram como cursor principal de fase.
3. Si Engram contradice un artefacto revisado, gana el artefacto.

Archivos relacionados:

1. `.engram/config.json` - derivado, regenerado por `./install.sh`
2. `.engram/chunks/` - chunks sincronizados que SI deben versionarse
3. `.engram/manifest.json` - manifiesto de sincronizacion que SI debe versionarse
4. `.devin/rules/engram.md` - protocolo operativo de memoria
5. `.githooks/post-commit`, `.githooks/post-merge` y `.githooks/post-rewrite` - sincronizacion automatica con Engram

Convencion de versionado:

1. `.engram/chunks/` y `.engram/manifest.json` deben estar en control de versiones.
2. Esos archivos son parte del mecanismo de continuidad compartida de Engram entre ramas, clones y maquinas.
3. `.engram/config.json` sigue siendo derivado local y puede regenerarse con `./install.sh`.

## Hooks Git

Los hooks viven en `.githooks/`.

1. `post-commit` registra commits normales en Engram.
2. `post-merge` importa memorias, registra merges y cubre `git pull` cuando integra via merge.
3. `post-rewrite` importa memorias, registra rebases y cubre `git pull --rebase`.
4. `post-commit` tambien auto-commitea `.engram/` con `chore: sync engram memories` cuando la exportacion genera cambios reales.
5. Si un commit solo toca `.engram/`, `post-commit` no vuelve a registrar memoria ni a exportar chunks, para evitar que reaparezcan cambios de sincronizacion en pruebas manuales.
6. Ese auto-commit usa una guarda por variable de entorno y excluye el mensaje `chore: sync engram memories` para evitar recursion infinita.
7. `.githooks/_engram.env` es un derivado generado por `./install.sh`.

Flujo de sincronizacion:

1. `post-commit` hace `engram save`, luego `engram sync --export` y auto-commitea `.engram/` si detecta cambios pendientes.
2. `post-merge` hace `engram sync --import`, registra el merge y luego `engram sync --export`.
3. `post-rewrite` hace `engram sync --import`, registra el rebase y luego `engram sync --export`.
4. Si el commit actual solo contiene cambios en `.engram/`, `post-commit` sale sin generar nuevas memorias.

Si cambias `project-config.toml`, vuelve a ejecutar `./install.sh`.

## Metodologia sGen / BMAD

Este repositorio usa un modelo conceptual por fases.

1. F0 - Foundation
2. F1 - Analysis
3. F2 - Planning
4. F2 -> F3 - Technical handoff
5. F3 - Solutioning
6. F4 - Implementation

Reglas clave:

1. El workflow define el marco.
2. Los artefactos en disco definen el estado real.
3. Las skills de BMAD ejecutan el trabajo.
4. Engram preserva continuidad y decisiones.

Archivo principal del modelo:

1. `.devin/rules/workflow.md`

## Orquestacion

La orquestacion en este repo es deliberadamente ligera.

1. No hay un state engine oculto.
2. La fase actual no se infiere desde memoria, sino desde artefactos revisados.
3. Las reglas de `.devin/rules/` orientan el comportamiento.
4. BMAD aporta las skills de ejecucion.
5. Engram mantiene memoria operativa entre sesiones.

## Archivos importantes

1. `project-config.toml` - fuente canonica de `project key` y `project mode`
2. `install.sh` - propagacion de configuracion y preparacion local
3. `.devin/rules/workflow.md` - modelo conceptual del flujo
4. `.devin/rules/project.md` - espejo legible para reglas
5. `.devin/rules/engram.md` - protocolo de memoria
6. `_bmad-output/` - artefactos de trabajo por fase

## Uso recomendado

1. Configura `project-config.toml` si necesitas cambiar la identidad del proyecto.
2. Ejecuta `./install.sh`.
3. Trabaja siguiendo las reglas de `.devin/rules/`.
4. Usa los artefactos revisados como referencia de estado.
5. Deja que los hooks sincronicen continuidad en Engram.

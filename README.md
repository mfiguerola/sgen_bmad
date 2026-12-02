# sgen_bmad

Repositorio base para trabajar con sGen sobre BMAD, con memoria persistente en Engram y una instalacion ligera de hooks para sincronizar contexto operativo.

## Que incluye

1. Orquestacion conceptual del flujo sGen/BMAD por fases.
2. Reglas operativas en `.devin/rules/`.
3. Persistencia de decisiones y continuidad con Engram.
4. Hooks Git para importar y exportar memoria de Engram en commits, merges y rebases, y merge driver para el manifest de chunks.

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
5. Registra el merge driver `merge.engram-manifest` en el git config local.
6. Sincroniza las lineas derivadas en `.devin/rules/project.md`.
7. Propaga el `project key` a `.devin/rules/engram.md`.

## Engram

Engram se usa como capa de continuidad, no como fuente de verdad del workflow.

Politica de guardado:

1. Guardar solo conocimiento durable: decisiones y trade-offs, convenciones de equipo, bugs con causa raiz, descubrimientos no obvios y patrones que deba seguir la implementacion.
2. No guardar progreso rutinario, lecturas de archivos, resumenes de sesion ni tareas completadas sin valor durable.
3. El `project key` (`sgen_bmad`) se pasa siempre de forma explicita en cada llamada a Engram.
4. No usar Engram como cursor principal de fase.
5. Si Engram contradice un artefacto revisado, gana el artefacto.

Sesiones:

1. La gestion de sesion es opt-in y la controla el usuario.
2. No se inicia ni se cierra sesion automaticamente; por defecto se asume continuidad del trabajo actual.
3. `mem_session_start`, `mem_session_summary` y `mem_session_end` solo se ejecutan cuando el usuario lo pide explicitamente.
4. Tras una compactacion no se crea un resumen de sesion automatico; solo se recupera contexto relevante con `mem_context`.

Archivos relacionados:

1. `.engram/config.json` - versionado; `./install.sh` lo regenera desde `project-config.toml`
2. `.engram/chunks/` - chunks sincronizados que SI deben versionarse
3. `.engram/manifest.json` - manifiesto de sincronizacion que SI debe versionarse
4. `.devin/rules/engram.md` - protocolo operativo de memoria
5. `.githooks/commit-msg`, `.githooks/post-commit`, `.githooks/post-merge` y `.githooks/post-rewrite` - validacion de commits y sincronizacion automatica con Engram
6. `.githooks/merge-engram-manifest` y `.gitattributes` - merge driver para `.engram/manifest.json`

Convencion de versionado:

1. `.engram/chunks/` y `.engram/manifest.json` deben estar en control de versiones.
2. Esos archivos son parte del mecanismo de continuidad compartida de Engram entre ramas, clones y maquinas.
3. `.engram/config.json` tambien esta versionado y se regenera con `./install.sh`; mantiene `project_name` sincronizado con `project-config.toml`.

## Hooks Git

Los hooks viven en `.githooks/` y `./install.sh` los activa configurando `core.hooksPath`.

1. `commit-msg` valida Conventional Commits y limita el asunto a 72 caracteres.
2. `post-commit` exporta las memorias locales a `.engram/` y crea un commit de sincronizacion (`chore: sync engram memories`) solo cuando `.engram/` tiene cambios.
3. `post-merge` importa las memorias del equipo tras merges y pulls. Nunca escribe en `.engram/` ni crea commits.
4. `post-rewrite` importa las memorias del equipo tras un rebase. Nunca escribe en `.engram/`.
5. `.githooks/_engram.env` es un derivado generado por `./install.sh`.

Flujo de sincronizacion:

1. `post-commit` hace `engram sync --export` y auto-commitea `.engram/` si detecta cambios pendientes.
2. `post-merge` y `post-rewrite` solo hacen `engram sync --import`: la importacion no genera commits, de modo que el export y su commit ocurren despues, en el siguiente `post-commit`.
3. El auto-commit usa una guarda por variable de entorno (`ENGRAM_SYNC_POST_COMMIT`) y excluye el mensaje `chore: sync engram memories` para evitar recursion infinita.

Para verificar la configuracion activa:

```sh
git config --get core.hooksPath
```

La salida esperada es `.githooks`.

Si cambias `project-config.toml`, vuelve a ejecutar `./install.sh`.

## Merge driver de Engram

`.engram/manifest.json` es un registro append-only de chunks. Cada desarrollador anade entradas al final del array, por lo que el merge textual conflictua cuando ambas ramas tocan la misma zona.

Para evitarlo, el repo define un **merge driver custom** de Git. No es un hook: ningun hook puede resolver conflictos, porque `post-merge` corre despues y solo si el merge ya termino sin conflicto. El merge driver es la unica primitiva de Git que produce contenido unido durante el merge.

1. `.gitattributes` (versionado) selecciona el driver para `.engram/manifest.json` con el atributo `merge=engram-manifest`.
2. `install.sh` registra el driver en el git config **local** (`merge.engram-manifest.driver`); ese config no viaja con el repo.
3. El driver hace la union 3-way por chunk id: los ids son unicos y el contenido de cada chunk vive en su propio fichero `.engram/chunks/<id>.jsonl.gz`, que nunca conflictua.
4. Ante ids duplicados gana `ours`; el orden resultante preserva el de `base` y anade las entradas nuevas de `theirs` y `ours` al final.
5. Si el driver no esta registrado o falla, Git cae al merge textual estandar: conflicto manual, sin perdida de datos.

Requisito por clone: tras clonar, ejecuta `./install.sh` una vez. Sin ese paso, los conflictos textuales del manifest vuelven.

Para verificar que el driver esta registrado:

```sh
git config --get merge.engram-manifest.driver
git check-attr merge .engram/manifest.json
```

La salida esperada es el comando del driver y `merge: engram-manifest`.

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
6. `.gitattributes` - selecciona el merge driver de `.engram/manifest.json`
7. `.githooks/merge-engram-manifest` - union 3-way del manifest de chunks
8. `_bmad-output/` - artefactos de trabajo por fase

## Uso recomendado

1. Configura `project-config.toml` si necesitas cambiar la identidad del proyecto.
2. Ejecuta `./install.sh`.
3. Trabaja siguiendo las reglas de `.devin/rules/`.
4. Usa los artefactos revisados como referencia de estado.
5. Deja que los hooks sincronicen continuidad en Engram.

#!/bin/sh

set -eu

ROOT_DIR=$(pwd)
PROJECT_CONFIG="$ROOT_DIR/project-config.toml"
GITHOOKS_DIR="$ROOT_DIR/.githooks"
ENGRAM_CONFIG_DIR="$ROOT_DIR/.engram"
ENGRAM_CONFIG_FILE="$ENGRAM_CONFIG_DIR/config.json"
HOOK_ENV_FILE="$GITHOOKS_DIR/_engram.env"

read_toml_string() {
    key=$1
    file=$2
    awk -F ' = ' -v target="$key" '
        $1 == target {
            value = $2
            gsub(/^"|"$/, "", value)
            print value
            exit
        }
    ' "$file"
}

printf 'Configurando hooks y Engram...\n'

if [ ! -d "$ROOT_DIR/.git" ]; then
    printf 'Error: no se encontro .git. Ejecuta este script desde la raiz del repositorio.\n' >&2
    exit 1
fi

if [ ! -f "$PROJECT_CONFIG" ]; then
    printf 'Error: no se encontro %s\n' "$PROJECT_CONFIG" >&2
    exit 1
fi

if [ ! -d "$GITHOOKS_DIR" ]; then
    printf 'Error: no se encontro %s\n' "$GITHOOKS_DIR" >&2
    exit 1
fi

PROJECT_KEY=$(read_toml_string "key" "$PROJECT_CONFIG")
PROJECT_MODE=$(read_toml_string "mode" "$PROJECT_CONFIG")

if [ -z "$PROJECT_KEY" ]; then
    printf 'Error: no se pudo leer project.key desde %s\n' "$PROJECT_CONFIG" >&2
    exit 1
fi

mkdir -p "$ENGRAM_CONFIG_DIR"

cat > "$ENGRAM_CONFIG_FILE" <<EOF
{
  "project_name": "$PROJECT_KEY"
}
EOF

cat > "$HOOK_ENV_FILE" <<EOF
PROJECT_NAME="$PROJECT_KEY"
EOF

chmod +x "$GITHOOKS_DIR"/*
git config core.hooksPath .githooks

# Merge driver semantico para .engram/manifest.json (ver .gitattributes).
# Git exige registrar los merge drivers en el git config local: el atributo
# merge=engram-manifest solo selecciona el driver, no lo define.
# Ruta relativa al raiz del repo (git ejecuta el driver con cwd = working tree).
git config merge.engram-manifest.name 'Union 3-way del registro de chunks de Engram'
git config merge.engram-manifest.driver '.githooks/merge-engram-manifest %O %A %B %L %P'

PROJECT_MD="$ROOT_DIR/.devin/rules/project.md"
if [ -f "$PROJECT_MD" ]; then
    awk -v project_key="$PROJECT_KEY" -v project_mode="$PROJECT_MODE" '
        /^- \*\*Project key\*\*:/ {
            print "- **Project key**: `" project_key "`"
            next
        }
        /^- \*\*Project mode\*\*:/ {
            print "- **Project mode**: `" project_mode "`"
            next
        }
        /^Use / {
            print "Use `project: \"" project_key "\"` in ALL Engram calls (`mem_save`, `mem_search`, `mem_context`, `mem_session_start`, `mem_session_summary`, `mem_session_end`)."
            next
        }
        { print }
    ' "$PROJECT_MD" > "$PROJECT_MD.tmp"
    mv "$PROJECT_MD.tmp" "$PROJECT_MD"
fi

ENGRAM_MD="$ROOT_DIR/.devin/rules/engram.md"
if [ -f "$ENGRAM_MD" ]; then
    awk -v project_key="$PROJECT_KEY" '
        /^The project key is strictly / {
            print "The project key is strictly `" project_key "` — you MUST explicitly pass \"" project_key "\" in the `project` field of every Engram call. Do not try to infer it from the directory or use empty/root values."
            next
        }
        { print }
    ' "$ENGRAM_MD" > "$ENGRAM_MD.tmp"
    mv "$ENGRAM_MD.tmp" "$ENGRAM_MD"
fi

if command -v engram >/dev/null 2>&1; then
    ENGRAM_VERSION=$(engram --version 2>/dev/null || printf 'unknown')
    printf 'Engram detectado: %s\n' "$ENGRAM_VERSION"

    if engram sync --status >/dev/null 2>&1; then
        printf 'Engram sync disponible para el proyecto: %s\n' "$PROJECT_KEY"
    else
        printf 'Aviso: esta version de engram no soporta sync o no esta operativo.\n'
    fi
else
    printf 'Aviso: engram no esta instalado. Los hooks quedaran listos igualmente.\n'
fi

printf 'Instalacion completada.\n'
printf 'Project key propagada: %s\n' "$PROJECT_KEY"
printf 'Hooks configurados en .githooks/\n'

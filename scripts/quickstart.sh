#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="068"
SKILL_SLUG="sql-time-series-iot-telemetry"
REPO_URL="https://github.com/vbc-official/sql-time-series-iot-telemetry.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Ingestion Rate & Payload" "Events/sec, batch size, and number of tags/metrics per event."
  printf '  - %s: %s\n' "Query Patterns" "Latest-value lookups, time-range aggregations, and gap-filling needs."
  printf '  - %s: %s\n' "Retention & Downsampling" "Raw retention (e.g., 14 days) vs aggregated retention (e.g., 2 years)."
  printf '  - %s: %s\n' "Database Platform" "PostgreSQL + partitioning, TimescaleDB, or ClickHouse/DuckDB."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Time-partitioned telemetry DDL with dimension separation and aligned indexes."
  printf '%s\n' "2. [ ] Batched ingestion pattern (COPY or multi-row INSERT)."
  printf '%s\n' "3. [ ] Downsampling rollup SQL (min, max, sum, count) and retention drop schedule."
  printf '%s\n' "4. [ ] Partition-pruning verification via EXPLAIN (ANALYZE)."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac

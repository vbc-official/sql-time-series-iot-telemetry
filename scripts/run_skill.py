#!/usr/bin/env python3
"""Python runner and input validator for sql-time-series-iot-telemetry."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "068",
  "slug": "sql-time-series-iot-telemetry",
  "title": "Storing and Querying High-Volume Time-Series and Telemetry Data",
  "description": "Designs scalable time-series schemas using time-bucketed partitioning, BRIN/TimescaleDB compression, continuous aggregates, and retention policies.",
  "category": "Database & SQL Engineering",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Ingestion Rate & Payload",
      "detail": "Events/sec, batch size, and number of tags/metrics per event."
    },
    {
      "field": "Query Patterns",
      "detail": "Latest-value lookups, time-range aggregations, and gap-filling needs."
    },
    {
      "field": "Retention & Downsampling",
      "detail": "Raw retention (e.g., 14 days) vs aggregated retention (e.g., 2 years)."
    },
    {
      "field": "Database Platform",
      "detail": "PostgreSQL + partitioning, TimescaleDB, or ClickHouse/DuckDB."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Design Narrow, Partitioned Telemetry Schema",
      "actions": [
        "Separate static device metadata into a small dimension table and keep the telemetry table narrow: (ts TIMESTAMPTZ NOT NULL, device_id BIGINT, metric_val DOUBLE PRECISION).",
        "Partition by time chunks (e.g., 1 day or 1 week) so chunk sizes fit comfortably in RAM."
      ]
    },
    {
      "stepTitle": "Optimize Ingestion Batching",
      "actions": [
        "Batch inserts (500-5,000 rows per INSERT or COPY) instead of single-row autocommit inserts to reduce WAL and index overhead.",
        "Include an idempotency/dedup key or ON CONFLICT DO NOTHING if sensor retries can produce duplicate timestamps."
      ]
    },
    {
      "stepTitle": "Index for Time and Entity Lookups",
      "actions": [
        "Use composite B-tree (device_id, ts DESC) for per-device time-range and latest-value queries.",
        "Use BRIN (ts) on pure append-only time scans where B-tree index size is prohibitive."
      ]
    },
    {
      "stepTitle": "Build Downsampled Rollup Tables",
      "actions": [
        "Maintain 1-minute and 1-hour rollup tables (storing min, max, sum, count) via TimescaleDB Continuous Aggregates or scheduled incremental SQL jobs.",
        "Store sum and count separately so higher-level averages can be accurately re-aggregated without averaging averages."
      ]
    },
    {
      "stepTitle": "Automate Compression and Retention",
      "actions": [
        "Compress older chunks (e.g., > 7 days old) in TimescaleDB or export to Parquet before dropping expired raw partitions.",
        "Query EXPLAIN (ANALYZE) on dashboard time ranges to confirm chunk/partition pruning."
      ]
    }
  ],
  "rules": [
    "Weighted Average Rule: Store sum and count in rollup tables, never just avg, so 1-hour rollups can be computed accurately from 1-minute rollups.",
    "Chunk Sizing: Target active time chunks whose B-tree indexes fit within 25-50% of available RAM.",
    "Ingestion Rule: Batching 1,000 rows per transaction reduces WAL/fsync overhead by > 10x compared to 1,000 individual inserts."
  ],
  "pitfalls": [
    "Using an unindexed JSONB blob for all sensor tags and querying arbitrary keys across 500M rows.",
    "Averaging pre-computed averages across unequal sample counts during downsampling, producing mathematically wrong metrics.",
    "Running DELETE FROM telemetry WHERE ts < NOW() - INTERVAL '30 days', causing massive table bloat instead of dropping partitions."
  ],
  "checklist": [
    "Time-partitioned telemetry DDL with dimension separation and aligned indexes.",
    "Batched ingestion pattern (COPY or multi-row INSERT).",
    "Downsampling rollup SQL (min, max, sum, count) and retention drop schedule.",
    "Partition-pruning verification via EXPLAIN (ANALYZE)."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

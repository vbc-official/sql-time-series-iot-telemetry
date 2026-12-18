import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}

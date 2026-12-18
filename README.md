# Storing and Querying High-Volume Time-Series and Telemetry Data (Lưu trữ và Truy vấn Dữ liệu Time-Series và Telemetry Dung lượng Lớn)

> **Category / Danh mục:** Database & SQL Engineering | **Repository:** `vbc-official/sql-time-series-iot-telemetry` | **License:** MIT

- **EN:** Designs scalable time-series schemas using time-bucketed partitioning, BRIN/TimescaleDB compression, continuous aggregates, and retention policies.
- **VI:** **Lưu trữ và Truy vấn Dữ liệu Time-Series và Telemetry Dung lượng Lớn** - Thiết kế schema time-series mở rộng cao bằng phân vùng theo khung thời gian, nén BRIN/TimescaleDB, continuous aggregates và chính sách lưu giữ dữ liệu.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Storing and Querying High-Volume Time-Series and Telemetry Data** (**Lưu trữ và Truy vấn Dữ liệu Time-Series và Telemetry Dung lượng Lớn**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Ingesting high-frequency IoT sensor readings, application metrics, financial ticks, or audit events.
- Time-range dashboard queries are slowing down as raw event tables grow into hundreds of millions of rows.
- Implementing downsampling (1-second raw -> 1-minute/1-hour rollups) and automated expiration.

**Sample Prompts (EN / VI):**
- *"Use `sql-time-series-iot-telemetry` to execute Storing and Querying High-Volume Time-Series and Telemetry Data for my current project."*
- *"Áp dụng skill `sql-time-series-iot-telemetry` (Lưu trữ và Truy vấn Dữ liệu Time-Series và Telemetry Dung lượng Lớn) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Storing and Querying High-Volume Time-Series and Telemetry Data."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Time-series data is append-only and queried almost exclusively by (device/entity_id, time_range); align storage and partitioning to time.
- Use narrow numeric types, columnar compression (TimescaleDB hypertables or ClickHouse), and BRIN indexes to cut storage by 5-15x.
- Pre-compute rollups (1-min, 1-hour min/max/avg/count) so long-range dashboards never scan raw second-level telemetry.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Ingestion Rate & Payload** | Events/sec, batch size, and number of tags/metrics per event. |
| **Query Patterns** | Latest-value lookups, time-range aggregations, and gap-filling needs. |
| **Retention & Downsampling** | Raw retention (e.g., 14 days) vs aggregated retention (e.g., 2 years). |
| **Database Platform** | PostgreSQL + partitioning, TimescaleDB, or ClickHouse/DuckDB. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Ingestion Rate & Payload": "<Events/sec, batch size, and number of tags/metri>",
  "Query Patterns": "<Latest-value lookups, time-range aggregations, a>",
  "Retention & Downsampling": "<Raw retention (e.g., 14 days) vs aggregated rete>",
  "Database Platform": "<PostgreSQL + partitioning, TimescaleDB, or Click>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Design Narrow, Partitioned Telemetry Schema
  - Separate static device metadata into a small dimension table and keep the telemetry table narrow: (ts TIMESTAMPTZ NOT NULL, device_id BIGINT, metric_val DOUBLE PRECISION).
  - Partition by time chunks (e.g., 1 day or 1 week) so chunk sizes fit comfortably in RAM.

### Step 2: Optimize Ingestion Batching
  - Batch inserts (500-5,000 rows per INSERT or COPY) instead of single-row autocommit inserts to reduce WAL and index overhead.
  - Include an idempotency/dedup key or ON CONFLICT DO NOTHING if sensor retries can produce duplicate timestamps.

### Step 3: Index for Time and Entity Lookups
  - Use composite B-tree (device_id, ts DESC) for per-device time-range and latest-value queries.
  - Use BRIN (ts) on pure append-only time scans where B-tree index size is prohibitive.

### Step 4: Build Downsampled Rollup Tables
  - Maintain 1-minute and 1-hour rollup tables (storing min, max, sum, count) via TimescaleDB Continuous Aggregates or scheduled incremental SQL jobs.
  - Store sum and count separately so higher-level averages can be accurately re-aggregated without averaging averages.

### Step 5: Automate Compression and Retention
  - Compress older chunks (e.g., > 7 days old) in TimescaleDB or export to Parquet before dropping expired raw partitions.
  - Query EXPLAIN (ANALYZE) on dashboard time ranges to confirm chunk/partition pruning.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Weighted Average Rule: Store sum and count in rollup tables, never just avg, so 1-hour rollups can be computed accurately from 1-minute rollups.
- Chunk Sizing: Target active time chunks whose B-tree indexes fit within 25-50% of available RAM.
- Ingestion Rule: Batching 1,000 rows per transaction reduces WAL/fsync overhead by > 10x compared to 1,000 individual inserts.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Using an unindexed JSONB blob for all sensor tags and querying arbitrary keys across 500M rows.
- [!] Averaging pre-computed averages across unequal sample counts during downsampling, producing mathematically wrong metrics.
- [!] Running DELETE FROM telemetry WHERE ts < NOW() - INTERVAL '30 days', causing massive table bloat instead of dropping partitions.

### Verification Checklist
- [ ] Time-partitioned telemetry DDL with dimension separation and aligned indexes.
- [ ] Batched ingestion pattern (COPY or multi-row INSERT).
- [ ] Downsampling rollup SQL (min, max, sum, count) and retention drop schedule.
- [ ] Partition-pruning verification via EXPLAIN (ANALYZE).

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/sql-time-series-iot-telemetry.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\sql-time-series-iot-telemetry` (Windows) or `~/.gemini/config/plugins/sql-time-series-iot-telemetry` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/sql-time-series-iot-telemetry/` into `.agents/skills/sql-time-series-iot-telemetry` or `.claude/skills/sql-time-series-iot-telemetry`.

### Repository Layout / Cấu trúc tệp
```text
sql-time-series-iot-telemetry/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/sql-time-series-iot-telemetry/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).

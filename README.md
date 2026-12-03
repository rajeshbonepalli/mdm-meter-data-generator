# MDM / C2M / CCS Meter Data Generator

A zero-dependency Python CLI tool to generate synthetic utility meter readings (interval and scalar register reads) with controlled VEE (Validation, Editing, and Estimation) edge cases for testing **Oracle MDM, C2M, and CCS** integrations.

## Features
- **Baseline Profiles:** Realistic residential/commercial load curves (daytime peaks, overnight base loads).
- **Controlled Anomalies:**
  - **Gaps:** Missing interval blocks with cumulative register catch-up.
  - **Spikes:** High-usage anomalies to trigger High/Low VEE rules.
  - **Duplicates:** Identical timestamps/payloads to test IMD deduplication.
  - **Meter Exchanges:** Mid-stream meter swaps with `FINAL` removal reads and `INITIAL` install reads.
- **Multiple Output Formats:** Exports to **CSV**, **JSON**, and **Oracle IMD XML** (`D1-InitialMeasurementData` style).
- **Bulk Mode:** Generate test files across multiple Service Points for performance/load testing.

## Quick Start

### 1. Run directly from source (no install required)
```bash
PYTHONPATH=src python3 -m mdm_generator.cli --days 3 --format all --outdir ./output
```

### 2. Or install locally via pip
```bash
pip install -e .
mdm-gen --sp-id SP-99201 --days 2 --interval 15 --format csv
```

### 3. Bulk Multi-Service Point Generation
```bash
mdm-gen --sp-count 10 --days 2 --format csv --outdir ./output
```

## CLI Options

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--sp-id` | `SP-8849201` | Base Service Point ID |
| `--sp-count` | `1` | Number of Service Points to generate |
| `--days` | `2` | Number of days to simulate |
| `--interval` | `15` | Interval length in minutes (`5`, `15`, `60`) |
| `--uom` | `KWH` | Unit of Measure (`KWH`, `KW`, `CCF`, `THERMS`) |
| `--format` | `csv` | Output format: `csv`, `json`, `xml`, or `all` |
| `--outdir` | `./output` | Directory to save generated files |
| `--seed` | `42` | Random seed for reproducible test runs |

## Running Tests
```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

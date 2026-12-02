# RetailFlow | Incremental Retail Data Pipeline

A reproducible, AI-assisted portfolio project for ingesting retail transaction batches into a relational analytics warehouse. All input records are synthetic. Python 3.10+; no third-party packages required.

## Architecture
```mermaid
flowchart LR
 A[CSV batches] --> B[Extract and fingerprint]
 B --> C[Validate and normalize]
 C --> D[SQLite warehouse]
 C --> E[Quarantine]
 D --> F[SQL analytics]
 B --> G[Batch lineage]
```

## Quick start
```sh
python pipeline.py data/batch1.csv data/batch2.csv
python -m unittest discover -s tests -v
python analytics.py
```
Rerun the first command: identical file hashes are skipped. Identical order IDs with identical contents are deduplicated across batches; conflicting records are quarantined. Amounts are stored in integer cents, and each batch loads in a transaction. The normalized customer and product tables act as minimal dimensions; orders are the fact table. The pipeline preserves source batch fingerprints and rejection details. Use `--db other.db` for a fresh warehouse.

## Measured demo results
Two synthetic batches contain eight input rows: five inserted orders, one duplicate skipped, two invalid/conflicting records quarantined. Total revenue: 551.00 currency units. See TEST_RESULTS.txt for the recorded run.

## Scope and limitations
This is a local batch ETL prototype, not a production distributed system. Files are read into memory for fingerprinting. No live data, cloud deployment, streaming or orchestration is claimed. The sample contains one order line per order ID. Customer and product dimensions contain IDs only. Never publish real customer data or warehouse files. For further development, add scheduled ingestion, richer dimensions and a cloud warehouse.

## Personal validation
Run both batches, replay them, inspect the warehouse and quarantine, then add a new synthetic batch and verify totals before describing your own contribution in an application.

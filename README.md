# Azure Lakehouse Platform

An end-to-end **Azure data engineering** project, built by hand from an empty subscription to a governed, tested, monitored Lakehouse: the work a data engineer does across a career, from first portal click to platform-lead decisions.

> 🚧 **In progress.** Modules are published one at a time. The tracker below shows what's available.

## The scenario

**Kestrel Retail** (a fictional company) sells through 40 stores and an online shop. Its data is spread across a store point-of-sale database, an e-commerce order system, daily supplier files and a stream of website click events. Nobody trusts the numbers: finance, merchandising and marketing each have their own spreadsheet "truth".

You are the data engineer hired to build one platform on Azure that lands all of it, cleans it, models it and serves it, securely and at a cost the company can see and control.

## What makes this project different

| Principle | What it means for you |
|---|---|
| **Manual first** | Every Azure resource is created by **you, in the portal, Data Factory Studio or the Databricks UI**, click by click. All SQL, PySpark and pipeline logic is typed by you. Automation (CI/CD, infrastructure as code) arrives only in Level 3, as a skill you build on top of what you already understand |
| **Break-fix in every module** | Each module ships **broken code** with its real error message, and a **break-it lab** where you misconfigure Azure on purpose and fix it. From Level 3, **production incidents**: late data, duplicates, slow jobs, cost spikes, failed deployments |
| **Beginner → lead** | Level 1 assumes no Azure experience. Level 4 covers what senior and lead data engineers are expected to decide and defend: modelling, performance, governance, architecture |
| **Verify the AI** | Every module has AI-generated code or advice with planted mistakes for you to find, because reviewing AI output is now part of the job |
| **Interview-ready** | Every module ends with interview questions, graded by level |

## Target architecture

```
 Sources                       Ingest                 Lakehouse (ADLS Gen2 + Delta)               Serve
┌─────────────────────┐   ┌─────────────────┐   ┌───────────────────────────────────────────┐   ┌──────────────┐
│ Store POS (SQL DB)  │──▶│ Azure Data      │──▶│ bronze  ──▶  silver  ──▶  gold             │──▶│ SQL / BI     │
│ E-commerce orders   │──▶│ Factory         │   │ (raw)        (clean,       (star schema,    │   │ dashboards   │
│ Supplier files      │──▶│ (+ self-hosted  │   │              conformed)    aggregates)      │   │ data products│
│ Click events stream │──▶│  runtime)       │   │        Azure Databricks (Spark, Delta)      │   └──────────────┘
└─────────────────────┘   └─────────────────┘   └───────────────────────────────────────────┘
        Security: Entra ID · RBAC · managed identities · Key Vault · Unity Catalog
        Operations: budgets · Azure Monitor · alerts · Git · CI/CD · data-quality tests
```

## Curriculum

| # | Level | Module | Status |
|---|---|---|---|
| 1 | Foundations | [Azure foundations by hand: subscription, cost guardrails, resource organisation, access and policy](docs/01-azure-foundations.md) · [Lab](docs/01-lab-azure-foundations.md) | ✅ Available |
| 2 | Foundations | [Identity and secrets: Entra ID, groups, managed identities, Key Vault](docs/02-identity-and-secrets.md) · [Lab](docs/02-lab-identity-and-secrets.md) | ✅ Available |
| 3 | Foundations | Storage for analytics: ADLS Gen2, containers, hierarchical namespace, ACLs, lifecycle | ⬜ Next |
| 4 | Foundations | File formats and data layout: CSV, JSON, Parquet, Delta, partitioning | ⬜ |
| 5 | Foundations | SQL for data engineers: joins, window functions, CTEs, set logic, query plans | ⬜ |
| 6 | Foundations | Source systems: Azure SQL Database and an on-premises PostgreSQL | ⬜ |
| 7 | Platform | Azure Data Factory by hand: linked services, datasets, your first Copy pipeline | ⬜ |
| 8 | Platform | Data Factory in depth: parameters, expressions, Lookup/ForEach, metadata-driven ingestion | ⬜ |
| 9 | Platform | Hybrid ingestion: the self-hosted integration runtime | ⬜ |
| 10 | Platform | Azure Databricks: workspace, clusters, notebooks, access to the lake | ⬜ |
| 11 | Platform | PySpark from zero: DataFrames, transformations, joins, aggregations | ⬜ |
| 12 | Platform | Delta Lake and the medallion architecture: bronze, silver, gold | ⬜ |
| 13 | Production | Incremental loading: watermarks, CDC, MERGE, idempotency | ⬜ |
| 14 | Production | Data quality: expectations, quarantine, reconciliation | ⬜ |
| 15 | Production | Streaming: Auto Loader and Structured Streaming | ⬜ |
| 16 | Production | Orchestration: Data Factory + Databricks jobs, dependencies, retries, backfills | ⬜ |
| 17 | Production | Monitoring and alerting: Azure Monitor, Log Analytics, run history, SLAs | ⬜ |
| 18 | Production | Git and CI/CD: Data Factory and Databricks deployments across environments | ⬜ |
| 19 | Production | Security and cost engineering: private networking basics, least privilege, cost optimisation | ⬜ |
| 20 | Lead | Dimensional modelling: star schemas, slowly changing dimensions, grain | ⬜ |
| 21 | Lead | Spark performance: partitions, shuffles, skew, joins, file sizing, Z-order / liquid clustering | ⬜ |
| 22 | Lead | Governance: Unity Catalog, lineage, data contracts, access models | ⬜ |
| 23 | Lead | Architecture: trade-offs, design reviews, Fabric and Synapse compared | ⬜ |
| 24 | Lead | Capstone: incident week, design defence and interview preparation | ⬜ |

## How each module works

| Part | Purpose |
|---|---|
| **Theory page** | What, why, a real-world example, concepts, the portal steps in brief, expected results, common errors, Verify the AI, assignment, interview questions |
| **Lab page** | Click-by-click steps with pictures. You build everything yourself |
| **Break-fix** | `breakfix/module-XX/`: broken files with the error they produce. Fix them before reading the answer key in the lab |
| **Report back** | Each lab ends with what to send for review. Then the next module starts |

## Before you start

- An **Azure subscription** where you are **Owner** (a Free Trial or pay-as-you-go personal subscription).
- A modern browser. A laptop with Windows, macOS or Linux (Module 6 installs PostgreSQL locally).
- **Cost:** most modules cost nothing or a few rupees. Module 1 sets up a budget with alerts **before** anything else is created, and every lab ends with a clean-up section.

## Security rules for this repository

This repository is **public**. It never contains passwords, keys, tokens, connection strings, subscription or tenant IDs, private IP addresses, or real customer data. All data is generated and fictional. Screenshots you take during labs stay on your machine: the portal's address bar shows your subscription ID.

## Repository structure

```
azure-lakehouse-platform/
├── README.md
├── LICENSE
├── docs/
│   ├── 01-azure-foundations.md        Module 1 theory
│   ├── 01-lab-azure-foundations.md    Module 1 lab (manual, with pictures)
│   ├── 02-identity-and-secrets.md     Module 2 theory
│   ├── 02-lab-identity-and-secrets.md Module 2 lab
│   └── images/                        Lab pictures, one folder per module
├── breakfix/
│   ├── module-01/                     Broken Resource Graph queries to debug
│   └── module-02/                     Broken Python program that reads a Key Vault secret
├── tools/
│   └── lab-pictures/                  Source of the lab pictures (rendered by CI)
└── .github/workflows/
    └── render-lab-pictures.yml        CI: renders the pictures
```

Folders for data, SQL, notebooks and pipelines are added by the modules that use them.

## License

[MIT](LICENSE)

# Business Data Platform — Olist E-Commerce Analytics

[![Stack](https://img.shields.io/badge/Stack-Airflow%20%7C%20dbt%20Core%20%7C%20PostgreSQL%20%7C%20Polars-blue)](https://github.com/MatiasColladoCA/business-data)
[![Architecture](https://img.shields.io/badge/Architecture-Medallion%20(Bronze%20%E2%86%92%20Silver%20%E2%86%92%20Gold)-brightgreen)](https://github.com/MatiasColladoCA/business-data)
[![BI](https://img.shields.io/badge/BI-Metabase%20%7C%20Streamlit%20%7C%20Plotly-orange)](https://github.com/MatiasColladoCA/business-data)

End-to-end **ELT Data Engineering & Business Intelligence** platform built on the **Olist Brazilian E-Commerce** dataset (~100k relational orders). Implements a **Medallion Architecture (Bronze → Silver → Gold)** with **Apache Airflow** orchestration, **Polars** ingestion, **dbt Core** dimensional modeling and automated data quality testing on **PostgreSQL**, and dual analytical consumption via **Metabase** and **Streamlit/Plotly**.

---

## Architecture

```text
  SOURCE                  INGESTION & DWH                   TRANSFORMATION                 ANALYTICS
┌─────────────┐      ┌────────────────────────┐          ┌──────────────────┐          ┌─────────────────┐
│ Kaggle API  │ ───> │  PostgreSQL (Bronze)   │ ───────> │ dbt Core (Silver)│ ───────> │   Metabase BI   │
│ (Olist CSVs)│      │  Polars 1:1 Raw Load   │          │ Staging & Clean  │          │ (Self-Service)  │
└─────────────┘      └────────────────────────┘          └────────┬─────────┘          └─────────────────┘
                                                                  │
                                                                  ▼
                                                         ┌──────────────────┐          ┌─────────────────┐
                                                         │  dbt Core (Gold) │ ───────> │ Streamlit/Plotly│
                                                         │ Star Schema Marts│          │ (Custom Portal) │
                                                         └──────────────────┘          └─────────────────┘
                                  ▲                               │
                                  └────── [ Apache Airflow ] ─────┘
                                     (Orchestration & Quality Gates)
```

### Medallion Layers
1. **Bronze (`bronze` schema):** Automated batch download from Kaggle (`kagglehub`) and fast ingestion via **Polars** into raw PostgreSQL tables.
2. **Silver (`silver` schema):** Declarative **dbt Core** staging views (`stg_orders`, `stg_order_items`, `stg_products`, `stg_customers`) handling type casting, deduplication, and semantic standardization.
3. **Gold (`gold` schema):** Kimball dimensional star-schema tables (`fct_sales`, `dim_products`, `dim_customers`) materialized for analytical workloads.

---

## Quickstart

### Prerequisites
- Docker Engine (v24+) and Docker Compose (v2+)
- Git

### 1. Configure Environment
```bash
git clone https://github.com/MatiasColladoCA/business-data.git
cd business-data
cp .env.example .env
# Edit .env with your desired PostgreSQL and Airflow credentials
```

### 2. Start the Platform
```bash
docker compose up -d --build
```

### 3. Services & Ports

| Service | Local URL | Purpose | Credentials |
|---|---|---|---|
| **Apache Airflow** | `http://localhost:8080` | DAG orchestration (`olist_medallion_pipeline`) | `${AIRFLOW_USER}` / `${AIRFLOW_PASSWORD}` |
| **Metabase BI** | `http://localhost:3000` | Self-service BI & complex business reporting | Configured on first login |
| **Streamlit** | `http://localhost:8501` | Custom interactive sales & category dashboard | — |
| **PostgreSQL DWH** | `localhost:5432` | Analytical Data Warehouse (`${POSTGRES_DB}`) | `${POSTGRES_USER}` / `${POSTGRES_PASSWORD}` |

---

## Project Structure

```text
business-data/
├── dags/                      # Apache Airflow DAGs and extraction/loading tasks
│   ├── olist_pipeline.py      # Main Medallion DAG (Extract -> Bronze -> Silver -> Gold -> Test)
│   └── scripts/               # Kaggle download and Polars Bronze loader
├── dashboards/                # BI & Visualization layer
│   ├── Dockerfile.streamlit   # Containerized Streamlit app
│   ├── dashboard_ventas.py    # Interactive Streamlit + Plotly dashboard
│   ├── metabase_ventas_queries.sql
│   └── README_metabase.md
├── ingestion/                 # Data contracts and standalone ingestion helpers
│   ├── contratos/ventas.yml
│   └── import_olist.py
├── transformation/            # dbt Core project
│   ├── dbt_project.yml        # Medallion schema & materialization config
│   ├── profiles.yml           # Env-driven PostgreSQL connection
│   ├── macros/                # Custom schema naming macro
│   └── models/                # Silver views, Gold marts, sources.yml & schema.yml tests
├── docker-compose.yml         # Multi-container stack definition
├── Dockerfile.airflow         # Custom Airflow image with dbt Core & Polars
├── dev.sh                     # Local development helper script
└── .env.example               # Environment variable template
```

---

## Data Quality & Engineering Practices

- **Automated Testing (`dbt test`):** Every pipeline run executes declarative tests defined in `transformation/models/schema.yml` (`unique`, `not_null`, and referential integrity `relationships`) as a quality gate before BI consumption.
- **12-Factor Configuration:** All database and orchestrator credentials are strictly decoupled via `.env` and injected into Docker Compose, Python scripts, and `dbt` profiles.
- **Containerized Reproducibility:** Full local stack spins up via `docker compose up -d --build` with PostgreSQL healthchecks and isolated service volumes.

---

## Dataset Attribution

Uses the **Brazilian E-Commerce Public Dataset by Olist**, published on [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) under the **CC BY-NC-SA 4.0** license.

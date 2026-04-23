# Data Scraping & Orchestration

To maintain a constantly evolving set of valid Job objects, the architecture manages background indexing loops isolating the heavy ingestion loads securely away from Frontend User latency constraints entirely.

## Scrapy (`scraping/`)
Python-based native web spider framework.
- Specifically targets defined structural domain maps (e.g. valid job sites like LinkedIn or Indeed conceptually). 
- Isolates DOM query logic tightly, generating clean, standard JSON output definitions parsed strictly representing standard `JobOffer` parameters like Location, Source matching directly against DB models physically.

## Airflow Orchestration (`airflow/`)
Robust Task Dependency scheduling layer logic.
- Organizes Python DAGs effectively creating an isolated container runtime guaranteeing daily execution environments for Scrapy spiders transparently.
- Defines processing sequence: Scrape Data -> Sanitize Data -> Execute BERT Embeddings update -> Rebuild FAISS local matrix Index.

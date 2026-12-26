# Technical Audit

**Automated checks passed:** 31/31

| Check | Result | Detail |
|---|---|---|
| full dataset has 2,400 records | PASS | 2400 |
| all records pass Pydantic schema | PASS | errors=0 |
| all records pass Unicode validation | PASS | errors=0 |
| no exact or normalized duplicate texts | PASS | unique=2400/2400 |
| all records human_verified | PASS |  |
| all records synthetic source | PASS |  |
| 600 semantic groups | PASS | 600 |
| every group has all 4 variations exactly once | PASS |  |
| every group has a single intent and domain | PASS |  |
| intent distribution balanced | PASS |  |
| variation distribution balanced | PASS |  |
| domain distribution balanced | PASS |  |
| split counts 1696/352/352 | PASS |  |
| no semantic_group_id leakage across splits | PASS |  |
| split union equals full dataset | PASS |  |
| train split contains all 8 intents and 4 variations | PASS |  |
| validation split contains all 8 intents and 4 variations | PASS |  |
| test split contains all 8 intents and 4 variations | PASS |  |
| local parquet train columns | PASS |  |
| public parquet train columns | PASS |  |
| public parquet train matches split rows | PASS |  |
| local parquet validation columns | PASS |  |
| public parquet validation columns | PASS |  |
| public parquet validation matches split rows | PASS |  |
| local parquet test columns | PASS |  |
| public parquet test columns | PASS |  |
| public parquet test matches split rows | PASS |  |
| independent test has 400 records | PASS | 400 |
| independent test all human_verified | PASS |  |
| independent test has zero normalized overlap with synthetic dataset | PASS |  |
| independent test intents/variations all present | PASS |  |

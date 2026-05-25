# Database Design & Ingestion Normalization Model

This document outlines the architecture, database schema, multi-tenancy framework, audit tracking design, and data normalization strategy implemented in the **AetherESG** Platform.

---

## 1. Database Schema Design

The application utilizes an relational SQLite schema (migratable to PostgreSQL for production) optimized for fast ingestion, complete audit traceability, and analysis review workflows.

```mermaid
erDiagram
    COMPANY ||--o{ EMISSION_RECORD : "belongs to"
    DATA_SOURCE ||--o{ EMISSION_RECORD : "contains"
    
    COMPANY {
        int id PK
        string name "Unique Company Name"
    }

    DATA_SOURCE {
        int id PK
        string source_type "SAP | UTILITY | TRAVEL"
        string file_name "CSV File Name"
        datetime uploaded_at
    }

    EMISSION_RECORD {
        int id PK
        int company_id FK
        int source_id FK
        string category "Original CSV Category"
        string normalized_category "Standardized Category Name"
        decimal amount "Original Uploaded Amount"
        string unit "Original Uploaded Unit"
        decimal normalized_amount "Normalized Amount"
        string normalized_unit "Normalized Unit (Liters, kWh, km, nights)"
        string status "Pending | Approved | Rejected | Locked"
        boolean is_suspicious
        text suspicious_reason
        datetime created_at
        datetime updated_at
    }
```

### Explanation of Models and Fields

1. **Company**: Represents the business entity. Essential for multi-tenant isolation, allowing multiple companies to ingest their data into a single database instance safely.
2. **DataSource**: Captures metadata about the ingestion transaction. It tracks the origins of the data (e.g., SAP, Utility portal, Corporate Travel system), the specific file name uploaded, and the exact timestamp. This acts as the root of our data lineage tracking.
3. **EmissionRecord**: The central transactional model storing individual emissions activities. Rather than overwriting the raw inputs, it preserves the original category, amount, and unit alongside the normalized counterparts to make verification possible for auditors.

---

## 2. Multi-Tenancy Approach

AetherESG is designed using a **Shared Database, Shared Schema (Discriminator Column)** multi-tenancy pattern. 

* **How it works**: Every `EmissionRecord` is bound to a `Company` via a foreign key (`company_id`). 
* **API Filtering**: Query filters are applied at the database level to ensure an analyst or API request only retrieves records matching the client's tenant profile.
* **Default Tenant**: To ensure ease of testing, the platform automatically boots with a default company ("Acme Corporation") and binds ingested data to it if no specific company context is provided in the upload request.

---

## 3. Data Normalization Strategy

Normalizing energy and travel data is one of the most critical aspects of ESG reporting. Different departments and vendors export data using localized units and descriptions. 

During the ingestion process, the platform parses raw files and standardizes them using a unified mapping engine:

### A. Unit Standardisation
The platform translates all units to standard metric equivalents depending on the ingestion source:

| Source Type | Input Unit | Target Unit | Normalization Factor | Formula |
| :--- | :--- | :--- | :--- | :--- |
| **SAP** (Fuel) | Gallons | Liters | `3.78541` | `Liters = Gallons * 3.78541` |
| **SAP** (Fuel) | Liters | Liters | `1.0` | No change |
| **UTILITY** (Power) | MWh | kWh | `1000.0` | `kWh = MWh * 1000` |
| **UTILITY** (Power) | Wh | kWh | `0.001` | `kWh = Wh * 0.001` |
| **UTILITY** (Power) | kWh | kWh | `1.0` | No change |
| **TRAVEL** (Logistics) | Miles | km | `1.60934` | `km = Miles * 1.60934` |
| **TRAVEL** (Logistics) | km | km | `1.0` | No change |
| **TRAVEL** (Hotels) | Nights | nights | `1.0` | No change (preserved count) |

### B. Category Unification
Raw data sources use various descriptions for similar items. The parser unifies these into structured taxonomies:
* **SAP**: `"Diesel Fuel"` or `"Diesel"` $\rightarrow$ `"Fuel (Diesel)"`; `"Petrol Fuel"` or `"Petrol"` $\rightarrow$ `"Fuel (Petrol)"`.
* **UTILITY**: `"Electricity"` or `"Grid Electricity"` $\rightarrow$ `"Electricity (Grid)"`.
* **TRAVEL**: `"Flight Travel"`, `"Flight"` $\rightarrow$ `"Business Travel (Flight)"`; `"Hotel Stay"` or `"Hotel"` $\rightarrow$ `"Accommodation (Hotel)"`.

---

## 4. Audit Tracking & Record History

The database provides a solid foundation for third-party carbon accounting audits:

1. **Immutable Ingestion Lineage**: Each record points to a `DataSource` entry that records the exact filename and upload date.
2. **Raw Data Preservation**: Storing the raw ingested `amount` and `unit` ensures that an auditor can easily verify that the conversion equations were executed correctly.
3. **Suspicious Indicators**: If an ingestion exceeds standard parameters (e.g. `amount > 10,000`), the record is flagged `is_suspicious = True` and the `suspicious_reason` is set, ensuring analysts focus on anomalous rows.
4. **State Transition Controls**:
   * **Pending**: Initial ingestion state.
   * **Approved / Rejected**: Set by an analyst.
   * **Locked**: Once a record is validated, it can be marked as `Locked`. In this state, the record becomes **immutable** through the standard API, protecting it from modification or deletion during a year-end audit.

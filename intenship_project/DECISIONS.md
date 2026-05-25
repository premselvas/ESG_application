# Architectural Decision Record (ADR)

This document explains the architectural decisions, design assumptions, and technology choices behind the **AetherESG** Platform.

---

## 1. Choice of CSV Ingestion Mechanism

**Decision**: Implement CSV file uploading for multi-source ingestion rather than direct API synchronisation in this phase.

### Rationale:
* **Enterprise Feasibility**: In real-world enterprise environments, connecting directly to SAP ERPs, utility databases, or corporate booking portals requires months of security approvals, custom API keys, and firewall configurations. However, all these platforms natively support exporting report tables as CSV or Excel spreadsheets.
* **Format Flexibility**: CSV serves as an excellent "least common denominator." Analysts can export files from legacy systems and easily upload them without complex code changes.
* **Performance**: Parsing flat CSVs via `pandas` is extremely fast and can easily handle millions of rows in memory, making the ingestion pipeline highly responsive.

---

## 2. Simplified SAP, Utility, and Travel CSV Structures

**Decision**: Standardize CSV ingestion to a flat structure (`category,amount,unit`) with customized mappings per data source type.

### Rationale:
* **SAP Fuel**: Rather than dealing with complex SAP tables (like procurement item tables, billing codes, cost centers, and plants), we assume the procurement analyst has run a standard report filtering for fuel purchases and exported a simplified table.
* **Utility Electricity**: Utility provider portals are notoriously fragmented. By using a standard flat layout, we allow energy managers to export their billing histories from any local utility portal and upload them directly.
* **Corporate Travel**: Travel managers typically work with tools like Navan or Concur. These platforms export broad flight and lodging reports. A flattened CSV structure focusing on `category`, `amount`, and `unit` provides a lightweight representation of travel distances and hotel stays without requiring complex travel agency API integrations.

---

## 3. SQLite for Development & PostgreSQL for Production

**Decision**: Use SQLite for the development/testing environment and design the system to be fully compatible with PostgreSQL on Render.

### Rationale:
* **Zero-Config Development**: SQLite is a file-based database requiring no local installations or external servers. This makes setting up and launching the application in a workspace incredibly fast and robust.
* **Django ORM Abstraction**: Because the application uses the Django Object-Relational Mapper (ORM), switching the database from SQLite to a robust production engine like PostgreSQL requires nothing more than changing the environment variables in `settings.py`. All migrations, constraints, and queries remain identical.
* **Production Integrity**: SQLite is great for lightweight environments, but production deployment on Render uses a stateless container. SQLite database files would be wiped on every container restart. A managed PostgreSQL database ensures persistence and concurrent connection support.

---

## 4. Key Assumptions Made

1. **Company Initialization**: We assume a single multi-tenant company is active for basic usage. The platform will automatically seed an initial company named `"Acme Corporation"` to bind newly ingested records.
2. **Threshold for Suspicious Ingests**: The threshold for flagging a record as suspicious is hardcoded as `amount > 10,000`. In a production release, this would be a dynamic rule engine configured per-company and per-category (e.g. 10,000 kWh of electricity is normal, but 10,000 Gallons of diesel fuel is an anomaly).
3. **Analyst Capabilities**: Analysts are assumed to have administrative permission to review and audit. The "Locked" state represents a final administrative sign-off, rendering records immutable.
4. **Calculated Conversions**: We assume standard metric conversions (Gallons $\rightarrow$ Liters, MWh $\rightarrow$ kWh, miles $\rightarrow$ km) are appropriate for normalization. Standard conversion factors are constant and do not require dynamic web queries.

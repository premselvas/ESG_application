# System Architecture Trade-offs

This document highlights the strategic, intentional trade-offs made in the **AetherESG** architecture. By focusing on high-impact core requirements, we prioritized speed, clarity, and system robustness over complex enterprise components.

---

## 1. No Live SAP or Travel API Integrations

### Context:
In an ideal production ecosystem, ESG data would pull directly from enterprise ERP APIs (SAP S/4HANA OData services) and corporate booking systems (Concur/Navan APIs).

### Trade-off & Rationale:
* **Simplicity & Speed**: Integrating with live SAP sandboxes requires managing OAuth client credentials, complex network firewalls, and navigating custom ERP schemas.
* **Why Omitted**: To simulate the platform effectively, standard CSV uploads using realistic formats serve the exact same business purpose. They allow the engine to demonstrate data processing, parsing, normalization, and review workflows without being held back by external system downtimes, configuration delays, or api licensing fees.

---

## 2. No Complex Authentication Protocols (SSO/OAuth2)

### Context:
Enterprise portals require robust, multi-role single sign-on (SSO) integration via Okta, Active Directory, or OAuth2.

### Trade-off & Rationale:
* **Focus on Core Ingestion**: Setting up production-grade OAuth2 and role-based permissions takes considerable time and adds significant configuration noise (JWT management, token expiration, secure cookies, and CORS complications).
* **Why Omitted**: To ensure rapid development and keep the codebase simple and focused on emissions processing, we bypassed complex authentication screens. The system operates with a single unified analyst perspective. This allows the API views to remain simple, readable, and focused on normalisation and audit logging, which is the primary focus of the evaluation.

---

## 3. No PDF OCR Parse Engine

### Context:
Utility companies frequently deliver invoices as unstructured PDF documents, necessitating an Optical Character Recognition (OCR) parser or AI vision model (e.g., AWS Textract or custom fine-tuned models) to extract billing tables.

### Trade-off & Rationale:
* **Determinism & Cost**: OCR parsing is non-deterministic, prone to layout-change breakage, requires massive computing resources, and can easily run up substantial cloud API costs during batch processing.
* **Why Omitted**: Incorporating an OCR pipeline would shift the project focus from web engineering to machine learning. By utilizing standardized utility portal CSV extracts (which major providers like PG&E, National Grid, and EDF natively supply), we ensure that the ingestion remains 100% deterministic, highly performant, and reliable for auditing.

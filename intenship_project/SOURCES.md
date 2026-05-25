# Ingestion Source Material & Industry Research

This document details the background research on enterprise exports, utility bills, and corporate travel agency logs that informed the **AetherESG** ingestion interface and CSV formats.

---

## 1. SAP Export & Fuel Procurement Data

### Background Research:
In standard enterprise architectures, fuel and procurement data are processed using **SAP Materials Management (MM)** and **Financial Accounting (FI)** modules.
* **Procurement Reports**: Procurement leads typically run transactions such as `ME2N` (Purchase Orders by PO Number) or `MB51` (Material Document List) to export transactional logs.
* **Export Formats**: Standard SAP SAP GUI or SAP Fiori exports generate flat tables containing material numbers, supplier names, quantities, and units (often in Excel or CSV format).
* **Our Structure**: We simplified the standard SAP purchase export to target fuel materials. Instead of standard SAP columns like `MBLNR` (Material Document Number) or `WERKS` (Plant Code), we extract:
  * `category` (e.g., Diesel Fuel, Petrol Fuel)
  * `amount` (the volume purchased)
  * `unit` (the purchase unit, typically Liters or Gallons depending on the global location of the asset)

---

## 2. Utility Electricity CSV Research

### Background Research:
Utility companies globally are beginning to offer **Green Button Data** formats or CSV download options directly from customer portals.
* **Enterprise Accounts**: Multi-facility companies use corporate utility accounts (e.g., PG&E, National Grid, Duke Energy, EDF, E.ON) which offer centralized dashboard exports.
* **Format Variations**: These files typically contain interval reads (15-minute, hourly, or monthly bills) specifying electricity consumption. 
  * North American systems typically export in kilowatt-hours (`kWh`) or megawatt-hours (`MWh`).
  * European systems often include watt-hour (`Wh`) exports for small sub-metered equipment.
* **Our Structure**: AetherESG models this standard billing list. By accepting `kWh`, `MWh`, and `Wh`, our normalization layer models a realistic corporate dashboard capable of absorbing bills from multiple global utility providers and mapping them into a unified `kWh` database.

---

## 3. Concur/Navan Corporate Travel Research

### Background Research:
Corporate travel emissions are classified under **Scope 3 (Category 6: Business Travel)**. Platforms like **SAP Concur**, **Navan (formerly TripActions)**, and **Amex Global Business Travel** track and report on these emissions.
* **Report Layout**: Standard corporate travel reports contain flight segment logs (origin, destination, distance in miles or km) and hotel stay summaries (booking nights).
* **Distance Tracking**: Distances are typically computed via airport pairs and exported in miles or kilometers.
* **Accommodation Tracking**: Hotel stays are computed as total room-nights, which corresponds to Scope 3 Category 7 (Employee Commuting/Accommodation).
* **Our Structure**: We map this data by standardizing travel distances in miles to a unified `km` standard while preserving hotel stays as a count of `nights`. This matches standard GHG Protocol Corporate Value Chain calculations.

---

## 4. Why Sample Data Looks Realistic & Limitations

### Realism:
Our sample data replicates real enterprise scenarios:
* **SAP CSV**: Includes moderate quantities (e.g. 500 Liters of Diesel) alongside large bulk purchases (e.g. 12,000 Liters of Petrol, 1,200 Gallons of Diesel). The 12,000 Liter purchase represents a bulk fuel tank refill for on-site machinery and triggers our `is_suspicious` audit flag for analyst review.
* **Utility CSV**: Mixes different electricity units (`kWh` and `MWh`) which mimics a multi-facility company running a corporate account across a head office (using MWh) and small regional branches (using kWh).
* **Travel CSV**: Mixes miles and kilometers, representing standard international flight logging, and logs lodging under `nights`.

### Technical Limitations:
* **No Emission Factors**: In a full regulatory suite, normalized activities (Liters, kWh, km) would be multiplied by official carbon emission factors (e.g., US EPA, UK DEFRA, or IPCC databases) to compute CO2-equivalent metrics ($CO_2e$). This platform focuses on data ingestion, normalization, and analyst audit workflows, leaving emission factor calculations to secondary reporting tools.
* **Single Flat Files**: The CSV parser assumes the files are properly formatted with standard headers. In a production pipeline, a schema validator would check and handle malformed fields, date strings, or missing values gracefully.

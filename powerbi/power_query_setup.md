# Power Query setup

1. In Power BI Desktop, select **Get data → Text/CSV**.
2. Import the CSV files in `data/`.
3. Promote headers and set identifiers to Text, dates to Date, flags to Whole Number and hours/rates to Decimal Number.
4. Rename the imported tables to `FactAccessRequests`, `FactControlExceptions`, `FactITTickets`, `DimFirm`, `DimAdviser`, `DimAgency`, `DimDate` and `DimControlRule`.
5. Disable load for the three pre-aggregated summary CSVs; use them only to reconcile the model.
6. Apply the relationships documented in `model_spec.md`.

For portability, create a Power Query parameter named `ProjectRoot` and point it to the extracted repository folder. Build each file path as `ProjectRoot & "/data/<file>.csv"` rather than hard-coding a user-specific path.


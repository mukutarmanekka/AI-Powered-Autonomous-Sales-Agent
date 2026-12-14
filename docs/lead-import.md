# Lead Import

Upload a UTF-8 CSV through the Prospect Workspace. Required columns: `name`, `email`. Optional columns: `company`, `team_size`, `budget`, `need`, `timeline`, `consent_to_follow_up`.

- Maximum file size: 2 MB
- Maximum processed rows: 500
- Duplicate email addresses are skipped
- Consent defaults to false; only an explicit `true`, `yes`, or `1` in the CSV sets follow-up consent
- Every imported lead receives an audit event

`data/sample_leads.csv` contains synthetic test records with no follow-up consent.

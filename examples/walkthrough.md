# Worked example

A messy `Downloads` folder:

```
Downloads/
├── Invoice 2026.pdf
├── invoice-2026.pdf        (same bytes as above)
├── Holiday Photo.JPG
├── budget final.xlsx
└── setup.zip
```

Plan it (nothing moves):

```bash
python3 scripts/plan_organization.py ~/Downloads --hash-duplicates -o plan.json
```

The resulting plan is in [`example-plan.json`](example-plan.json). Highlights:

- `Invoice 2026.pdf` → `documents/invoice-2026.pdf`
- `invoice-2026.pdf` → `documents/invoice-2026-2.pdf`, flagged
  `duplicate_of: Invoice 2026.pdf` — flagged, **not** deleted; deleting the
  extra copy is a separate decision for the owner.
- `Holiday Photo.JPG` → `images/holiday-photo.jpg`
- `budget final.xlsx` → `spreadsheets/budget-final.xlsx`
- `setup.zip` → `archives/setup.zip`

The agent shows this plan, the owner approves (and separately decides about
the duplicate), files move with a manifest recording every source →
destination pair, and counts are verified against the plan. To undo, move
each destination back to its source from the manifest.

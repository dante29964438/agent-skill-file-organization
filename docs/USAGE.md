# How to use the file-organization skill

## What this skill produces

A **reversible organization plan** for a messy folder — every file mapped to
a proposed destination (`documents/invoice-2026.pdf`, `images/photo.jpg`, …)
with a reason — followed, only after you approve the plan, by the moves
themselves plus an undo manifest. Exact duplicates are flagged, never
deleted as part of organizing.

The included planner, `scripts/plan_organization.py`, produces the plan as
JSON. It never moves, renames, or deletes anything.

## Install or load the skill

1. Clone or download this repository.
2. Give `SKILL.md` to your agent the way your agent framework expects skills
   to be loaded (skills directory, system prompt, or project instructions).
   **Keep the YAML frontmatter at the top of `SKILL.md` intact** — the
   `name` and `description` fields are how agents discover when to use it.
3. Optionally make `scripts/plan_organization.py` available to the agent so
   it can generate plans mechanically instead of by hand. It needs only
   Python 3.9+ and the standard library.

## Copy-paste example request

> Use the file-organization skill on my `~/Downloads` folder. Show me the
> plan first — summary counts, any duplicates, and a sample of the moves —
> and don't move or delete anything until I approve it. After applying,
> give me the undo manifest.

## Step-by-step workflow

1. **Scope** — the agent confirms the directory, whether subfolders count,
   and anything that must not move. Defaults: top level only, hidden files
   excluded, symlinks skipped.
2. **Inventory** — counts, sizes, and extensions, so surprises surface early.
3. **Plan** — the agent runs the planner (or builds the same table by hand):
   destination, category, and reason for every file, using category folders
   and clean lowercase kebab-case names.
4. **Risk review** — duplicates, name collisions, and `other/` guesses are
   called out separately. Duplicates need their own deletion approval.
5. **Approval** — you approve, edit, or reject the plan. Nothing has moved.
6. **Apply** — files move exactly as planned; a manifest records every
   source → destination pair. An unexpected existing destination stops that
   file instead of overwriting it.
7. **Verify** — counts are checked against the plan, and you receive the
   manifest and the exact undo steps.

## Planner inputs and options

Run it directly if you like:

```bash
python3 scripts/plan_organization.py <directory> [options]
```

| Option | Meaning | Default |
| --- | --- | --- |
| `root` (positional) | Directory to scan | required |
| `--recursive` | Also scan subdirectories | off (top level only) |
| `--hash-duplicates` | Flag exact duplicates by SHA-256 content hash (same size checked first; slower on huge files) | off |
| `--include-hidden` | Include dotfiles and files under dot-directories | off |
| `--output PATH` / `-o PATH` | Write the JSON plan to a file instead of stdout | stdout |

Categories by extension: `documents`, `spreadsheets`, `presentations`,
`images`, `audio`, `video`, `archives`, `code`, and `other` for anything
unrecognized. Names are lowercased, non-alphanumeric runs become hyphens,
and collisions get a deterministic `-2`, `-3`, … suffix.

## What the output looks like

```json
{
  "version": 1,
  "root": "/home/you/Downloads",
  "summary": {"total_files": 3, "by_category": {"documents": 2, "images": 1},
              "duplicates": 1, "already_organized": 0},
  "actions": [
    {"source": "Invoice 2026.pdf", "destination": "documents/invoice-2026.pdf",
     "category": "documents", "reason": "extension '.pdf' maps to documents",
     "already_organized": false}
  ],
  "note": "Plan only: no files were moved. ..."
}
```

A duplicate action additionally carries `"duplicate_of": "<first copy>"`.
See `examples/` for a full worked example.

## Troubleshooting

- **`error: not a directory`** — the path is wrong or points at a file;
  check it and re-run. The planner exits with code 2 and changes nothing.
- **Empty plan** — the folder's files may all be hidden or in subfolders;
  add `--include-hidden` and/or `--recursive`.
- **Everything lands in `other/`** — the extensions aren't in the built-in
  map. That's a prompt to agree a scheme with your agent (or extend
  `CATEGORIES` in the script), not a failure.
- **Duplicate check is slow** — hashing reads file contents. Drop
  `--hash-duplicates` for a first pass, then hash only if needed.
- **A move would break an app** — if the folder is synced, shared, or part
  of a code project, paths may be referenced elsewhere. The skill tells the
  agent to ask first; keep those folders out of scope or move with care.

## Limitations

- Classification is by extension only; it does not read file contents
  (except hashing for duplicates) or understand what a document is about.
- Name cleaning is ASCII-oriented: non-ASCII letters become hyphens, so
  review names in other scripts before applying.
- The planner does not apply the plan. Applying — with a manifest and
  no-overwrite checks — is the agent's (or your) step after approval.
- Duplicate means byte-identical. Near-duplicates (same photo, different
  compression) are not detected.

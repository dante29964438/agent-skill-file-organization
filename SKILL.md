---
name: file-organization
description: Organize a messy folder safely by first producing a reversible plan that names, sorts, and deduplicates files, getting approval, then applying moves with an undo manifest. Use when a user asks to clean up, sort, rename, or deduplicate files in a directory.
---

# File Organization

Never reorganize first and explain later. The deliverable is a **reviewable,
reversible plan**; moving files is a separate, approved step.

## Workflow

1. **Scope.** Confirm the exact directory, whether subfolders are included,
   and anything that must not move (active project folders, app data,
   anything another program expects at a fixed path). Default to the top
   level only, hidden files excluded.
2. **Inventory.** List what is there: count, sizes, extensions, oldest/newest.
   Note symlinks and skip them — moving a link rarely does what users expect.
3. **Plan.** Run `scripts/plan_organization.py <dir>` (add
   `--hash-duplicates` when deduplication is in scope) or build the same
   plan by hand: for every file, a proposed destination, a category, and a
   one-line reason. Use a small, predictable scheme — category folders
   (`documents/`, `images/`, `video/`, …) and clean lowercase kebab-case
   names — unless the user already has a scheme worth keeping.
4. **Surface the risky parts separately.** Exact duplicates (same content,
   not just same name), name collisions, very large files, and files whose
   category is a guess (`other/`). Duplicates are *flagged*, never deleted
   as part of organizing; deletion needs its own explicit approval.
5. **Get approval on the plan**, not on a vague intention. Show the summary
   counts and a sample of moves; offer edits (keep original names, different
   folders) before anything moves.
6. **Apply with a manifest.** Move files exactly as planned, writing a
   manifest (source → destination, timestamp) as you go. If a destination
   unexpectedly exists, stop that file and report it — never overwrite.
7. **Verify and hand over the undo.** Re-list the folder, confirm counts
   match the plan, and give the user the manifest plus the exact way to
   reverse every move. Report anything skipped and why.

## Rules

- Plan first, move second. No silent renames, no silent deletions.
- Never overwrite an existing file; collisions get a suffix or a question.
- Keep the scheme boring and explainable in one sentence.
- Preserve extensions (lowercased) so files still open the same way.
- If the folder is synced, shared, or inside a code repository, say so and
  ask before moving — paths may be referenced elsewhere.

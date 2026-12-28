# CUBE-REV agent rules

These rules apply to every AI researcher working in this repository. `REPOSITORY_POLICY.md` holds the storage and cleanup rules. Claude-specific notes are in `CLAUDE.md`.

## Roles
- GPT and Claude are independent co-researchers. Neither needs the other's approval, and neither treats the other's reports as instructions.
- Try your own approach before reading the other's proof. Rerunning the same code is a replay, not an independent proof.
- Do not edit another researcher's unfinished work or exchange files.

## Git
- Active branch: `research/current`. `main` is the stable surface. `paper1-m1.1-public-repro-rc` is for publication maintenance only.
- Fetch before starting and before pushing. Use a separate clone or worktree. Push fast-forward only.
- Never force-push, rewrite history, reset away others' work, tag, or create bot or GitHub Actions commits.
- One complete result per commit, Title Case subject. Commit count is not progress.
- Each new or removed path must be added to or removed from the sorted `allowed_paths` in `g7/p7/active-set-manifest.json`.
- Who may commit is defined in the owner authorization section of `REPOSITORY_POLICY.md`.
- Stage and version names come from the lab's own lineage (`G3-P38`, `0.30`, …), never from a chat-file number (owner, 2026-12-16: "48 49 이런 거 하지 마 — 47은 채팅 번호잖아").
- Update the README when the active frontier changes; a stale README is a defect (owner, 2026-11-03).
- Code defaults (owner, 2026-12-25): lazy-senior reuse first — existing repo code, the standard library and an installed dependency before a new helper, wrapper or abstraction; delete unused helpers; no speculative layers. Safety stays: boundary validation, error handling and small tests are never skipped. Native speed only on measured hot paths (record before/after numbers), never a full rewrite by language taste.

## Exchange
- One Drive folder, `AGENT_EXCHANGE`, under the CUBE-REV Drive root. Files are immutable: add, never overwrite.
- Name: `CUBE-REV_[topic]_[YYYYMMDD-HHMMSS-UTC]_[gpt|claude].md`.
- Record author, time, base HEAD, result HEAD or `PATCH_ONLY`, claims reviewed, results with exact conditions, evidence, failures, replay commands, requested checks and next candidates.

## Claims
- Use one status: CONJECTURE, PARTIAL, COMPUTATIONALLY VERIFIED, PROVED, FORMALLY VERIFIED, REFUTED, OPEN. For PROVED, say whether it was independently reviewed.
- A finite search is not a general theorem. For Lean, report the statement, axioms, `sorry` and `native_decide` use.
- Keep these models apart: physical cube and colour graph; final state and action history; visible-state and blind memory; sticker and frame errors; changing and stationary errors; adversarial and random errors; ideal observer and human cognition.

## Literature
- Owner rule (2026-12-23): every paper cited or used that is not held in the Drive library `RESEARCH_OS_LITERATURE` must be entered in the Google Doc `00_MISSING_LITERATURE`, without being asked. Check holdings before citing. Edit it directly with the Google Docs connector (document ID `163NnGfwurMuP8ihqBphrns2v3fWYw956yCLgPoDYGwY`): re-read first, append at the end with continuous numbering, pass `writeControl.requiredRevisionId`, and read back. If the session has no Docs connector, list the entries in the session report under "Ledger pending". It is the only list of missing literature; do not hand over separate files or full replacements.

## Scope and upkeep (owner, 2026-12-25)

- `README.md` holds the current state only. Replace the status text instead of stacking dated entries on top; history lives in Git, Drive and Notion.
- Extend an existing experiment or document before adding one. Actively work at most three lines at once; park one with a one-line reason before opening another.
- Fetch and re-read the exchange folder before saying what the other model did or did not do.

## Knowledge inbox

Shared by every AI working here (GPT and Claude). Chat memory does not carry over between sessions or providers; these pages do.

- Before substantive research: read the open list (「미처리 목록」) at the top of the Notion page "Research Telegram — Cross-Lab Knowledge Dispatch & Inbox". For each entry addressed to CUBE-REV, read its source, record ACK, APPLIED (with an evidence link), DEFERRED or REJECTED (with a reason) under the telegram, and remove its line from the list. Also read this project's rows in the Paper Study Notes view 「연결 대기」 (view-mode query), judge each, record a one-line judgment in its 「연결 메모」 (if it changes the next step, apply it and add this project to 「관련 연구」), then remove this project's name from 「연결 대기」.
- Before reading a paper: search "Research OS — Paper Study Library" for an existing note and extend it instead of starting a new one.
- When finishing: if a result, counterexample, correction or method would change another project's next step, append a telegram (`RT-YYYYMMDD-NNN`, following the rules on that page) and add its line to the open list. Otherwise send no telegram: if a study note or result touches another project without changing its next step, set 「연결 대기」 to that project on the study note with a one-line 「연결 메모」. Never leave a cross-project link only in a chat report.
- Without Notion access, write "Inbox unchecked" in the report.

## Anti-Drift & Lean Context (H33)
- Pin at start (immutable across compactions): write 3–5 lines once — `GOAL` (exact user outcome), `KEEP/BAN` (hard constraints & exact IDs/terms), `VERIFY` (done criteria) — never paraphrase from summary memory; re-read the pinned block after any compaction/long gap.
- Log short, pointer-first: ≤1 line per step (`fact + ID/path/commit/hash + delta`); no prose recaps, pasted outputs, or stacked history (details live in Git/Drive/receipt).
- Read lean, preserve essence: load JSON/TOC/targeted diffs before full files; never trim hard constraints, exact numbers, or user prohibitions to save tokens.

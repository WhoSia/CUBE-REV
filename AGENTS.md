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
- If the tool in use cannot edit that file, give the owner only the new entries, numbered to follow the latest version, put them in the exchange record, and say that the file itself is unchanged. Do not hand over a full replacement: other labs edit the same file and a stale copy would delete their entries.

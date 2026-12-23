# CUBE-REV repository policy

CUBE-REV uses GitHub as the compact executable/reproducibility layer, not as the historical archive.

## Research OS binding

The global Research OS Runtime Bootstrap is the sole owner of cross-project runtime and authorship doctrine. This section is only the CUBE-REV routing binding; it must not fork or silently override global rules.

```yaml
cube_rev_research_os_binding:
  schema: cube-rev.research-os-binding.v1
  project_id: CUBE-REV
  aliases: ["CUBE-REV", "CUBE REV"]
  runtime_bootstrap_page: "3eaef561cf928120b0a6d2f0598f9b14"
  lab_entry_card_page: "3c4ef561cf9281f49013e1fe8bed990f"
  current_entry_index_page: "431ef561cf92813c9067f3101edbcecf"
  scientific_owner_page: "424ef561cf92810d9670dbb2caaec307"
  lineage_doctrine_page: "431ef561cf9281e68c0bfc5932de238d"
  expected_human_author_login: "WhoSia"
  branch_head_registry: "collection://bce82676-7d26-4118-a947-692187f8248c"
  active_branch: "research/current"
  history_authority: "human_only"
  automation_mode: "read_only_compute_audit_receipts"
```

On each research resumption, follow the Bootstrap's order: read the global Bootstrap, this Lab's Entry Card/current Entry Index, the current Registry head, and the live Git branch/head. Resolve the active scientific owner by semantic ID, not page title or recency alone. If Notion owner, Registry, and Git head disagree, stop promotion and set the route to `MANUAL_REVIEW`; do not guess which source is authoritative. The 0.30 scientific mainline is distinct from Paper 1 publication maintenance and archived R1.x material.

The physical-noise/error-budget work is a formal sensing subtrack. It is not evidence about human cognition or human observation behavior. Keep an explicit return edge to `CR-ORIGIN` / `CR-HUMAN` before making behavioral claims. This binding is a deterministic retrieval contract, not a background agent, scheduler, or cross-chat push; automation is request-driven and read-only.

## Durable branches

- `main` — deployed/public surface. Keep stable unless a deliberate public release or deployment transition is authorized.
- `research/current` — the single active research branch. All current experiments, schemas, manifests, receipts, analysis code, and release-preparation metadata belong here.

Do not create one branch per stage, court, generation, experiment, receipt, or snapshot. Temporary branches are allowed only for genuinely risky refactors or destructive migrations and must be merged or deleted promptly.

## Historical continuity

- Notion stores the canonical scientific narrative, verdicts, and lineage.
- Google Drive stores large raw data, literature, immutable byte snapshots, bundles, and release candidates.
- Git commit SHAs/tags identify important executable freezes.
- Branches are not archival snapshots.

The pre-P14 full-history bundle is the recovery surface for retired branches. Once a branch is represented in that sealed bundle and no longer serves the current executable lineage, delete the remote branch.

## Human-authored history and read-only automation

### Owner authorization (2026-12-23): GPT and Claude

The owner explicitly revoked CUBE-REV's BOT_CONTRIBUTION_ZERO / patch-only restriction and authorized **both GPT and Claude** to research, develop, test, create small verified commits, and fast-forward push to `research/current` without per-commit approval. This is a scoped CUBE-REV exception to the older cross-project read-only default. Commit attribution must use the owner's authorized WhoSia Git identity; verify actual author and committer after a commit. Never impersonate credentials, alter historical attribution, or claim that human review occurred when it did not.

The older `history_authority: "human_only"` and `automation_mode: "read_only_compute_audit_receipts"` lines in the binding are retained **only as legacy P7 audit compatibility strings** while that workflow requires them. They must not be interpreted as a prohibition on the owner-authorized GPT/Claude work above. This is not authorization for GitHub Actions or unattended GitHub bots to write history: CI workflows and bot tokens remain read-only. A subsequent coordinated change may migrate the legacy binding and its audit together.

Authorization does not extend to `main`, the Paper 1 branch, tags, releases, branch deletion, force pushes, history rewriting, or workflow changes. Use a separate worktree or clone, fetch/rebase safely, and push only fast-forward; on a rejected push, reread remote HEAD and resolve without overwriting another researcher. If the current tool cannot preserve WhoSia attribution or safe ref concurrency, prepare a patch instead of writing an incorrectly attributed commit.

### Default rule outside this authorization

All unlisted agents and all operations outside the explicitly authorized `research/current` development scope remain read-only unless separately approved by the owner. The agent may still prepare diffs, patches, tests, receipts, and rollback instructions. Do not conflate a direct, owner-authorized research-agent commit with autonomous GitHub Actions or a service bot writeback.

GitHub Actions and repository automation may compute, test, compare, and emit artifacts/receipts only. New or modified workflows must declare the minimum read-only token permission (`contents: read`), set `persist-credentials: false` on checkout, and must not write repository history or source-of-truth records. The P7 audit enforces the default-branch reachable author/committer check.

A commit-ready unit is one reusable result or concrete falsifier with its source, deterministic test, frozen receipt, scope ceiling, active-set manifest update, and rollback path. Keep units small and reviewable, but do not create commits per chat turn or per exploratory loop: commit count is not progress. Do not separate a claim from the code and evidence required to reproduce it.

## Continuous cleanup rule

At every stage transition:

1. remove superseded scripts, manifests, receipts, and experiment trees from the live research branch when they are not required to reproduce or interpret the current active lineage;
2. do not preserve obsolete stage trees merely because they are historically interesting;
3. prefer commit SHA/tag + Notion/Drive provenance over branch accumulation;
4. never put large raw datasets into Git history;
5. keep the remote branch set minimal: normally `main` + `research/current`, plus explicitly justified release branches that are still operationally needed (for example an active Paper 1 / Zenodo publication branch).

Practical rule:

> If deleting an old branch or artifact would not prevent reproduction, interpretation, deployment, or publication maintenance of the current active work, it should usually be retired.

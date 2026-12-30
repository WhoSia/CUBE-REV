# Claude entry notes

Read `AGENTS.md` and `REPOSITORY_POLICY.md` first.

- The owner authorized Claude on 2026-12-23 to commit and push verified work to `research/current` without asking each time.
- Set the identity in this clone only: `WhoSia <71053804+WhoSia@users.noreply.github.com>` for author and committer. Add no co-author or attribution trailer. `.claude/settings.json` turns the default one off.
- Commit often (owner request, 2026-12-23): commit and push each verified unit as soon as it passes, such as one proof, one computation with its receipt, one tool or one documented failure. Do not hold several finished results for one large commit.
- After each commit check `git log -1 --format='%an <%ae> | %cn <%ce>%n%B'`. After each push compare `git ls-remote origin refs/heads/research/current` with the local HEAD.
- Scheduled runs and live sessions overlap (2026-12-30: two of them solved the same problem within minutes). Fetch before fixing the topic, before writing a note, and before pushing. If the remote already has the same result, keep the stronger one and use yours as an independent check; do not push a duplicate.
- Remote checks: `gh api "repos/WhoSia/cube-rev/commits/<SHA>/check-runs?per_page=100"`. `gh run list` is refused in cloud sessions.
- A negative control has to fail. If it passes, the test does not reach the case it is meant to test; fix the test before reporting. Take every constant from the definition in the proof, not from a neighbouring script.
- Not covered by that authorization: `main`, the Paper 1 branch, tags, releases, branch deletion, history rewriting, workflow changes.
- If a push is refused, do not look for another route. Save `git format-patch` output to the exchange folder and report it.

## Skills and plugins

Checked on 2026-12-23. Repository rules override any skill step.

- `superpowers:verification-before-completion`: before writing PROVED, FORMALLY VERIFIED or "passes".
- `superpowers:systematic-debugging`: when a Lean build, a check or a replay fails.
- `superpowers:requesting-code-review`: for a main theorem, ask a separate agent to look for counterexamples. A review by the same model is not independent review.
- `anthropic-skills:ponytail`: for scripts and tools.
- Claude Science skills, when the session lists them: `lit-review`, `pdf-explore` and `citation-check` for novelty checks against originals; `tex-to-pdf` for a manuscript.
- Skill steps that wait for approval (`superpowers:brainstorming`) do not stop a scheduled run. No skill may create a branch or a pull request.
- No plugin is needed for Lean or the combinatorics: the directory search found none for this work (its one Lean plugin is for C#). Do not install a plugin without the owner's decision.

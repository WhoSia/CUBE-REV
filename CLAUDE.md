# Claude entry notes

Read `AGENTS.md` and `REPOSITORY_POLICY.md` first.

- The owner authorized Claude on 2026-12-23 to commit and push verified work to `research/current` without asking each time.
- Set the identity in this clone only: `WhoSia <71053804+WhoSia@users.noreply.github.com>` for author and committer. Add no co-author or attribution trailer. `.claude/settings.json` turns the default one off.
- Commit often (owner request, 2026-12-23): commit and push each verified unit as soon as it passes, such as one proof, one computation with its receipt, one tool or one documented failure. Do not hold several finished results for one large commit.
- After each commit check `git log -1 --format='%an <%ae> | %cn <%ce>%n%B'`. After each push compare `git ls-remote origin refs/heads/research/current` with the local HEAD.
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

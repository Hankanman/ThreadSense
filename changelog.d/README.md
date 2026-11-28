# Changelog fragments

Don't edit `CHANGELOG.md` directly.
Every change that users would notice adds one small Markdown file here instead.

- Name it after the change, e.g. `matter-collector.md` or your branch name.
  Any unique name works; the name never appears in the changelog.
- Write the entry as you would in `CHANGELOG.md`, usually a single `- ` bullet.
  Plain text is turned into a bullet automatically.
- Commit it with the change, in the pull request or in a direct commit to `main`.

After every push to `main`, the `Changelog` GitHub Actions workflow runs `tools/changelog_fragments.py`.
It inserts the fragments at the top of `## Unreleased` in `CHANGELOG.md` (newest first) and deletes them.
Nobody has to assemble the changelog by hand.

Why: when every pull request adds its line in the same place in `CHANGELOG.md`, any two open pull requests conflict as soon as one merges.
Separate files never conflict.

Pull requests that edit `CHANGELOG.md` directly fail the `Changelog` check.
A pull request without a fragment only gets a warning, since tests, refactors and docs-only changes usually don't need one.

Preview locally without changing anything:

```bash
python3 tools/changelog_fragments.py --dry-run
```

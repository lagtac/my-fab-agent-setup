# Git

- **R37 Use Conventional Commits.** Use Conventional Commits: `type(scope): sentence`.
- **R38 One logical change per commit.** Keep one logical change per commit.
- **R39 Read the staged diff before committing.** Read the staged diff before each commit.
- **R40 Use a branch and pull request for larger changes.** Use a branch and pull request for larger changes. Small fixes may go to main.
- **R41 Never commit unless asked; prompt at a finished change.** Never create a git commit unless the user or a skill explicitly asks for one. When a logical change is finished, tell the user "now is a good time to commit". Leave changes uncommitted so the diff stays clean and reviewable as the user's review state.
- **R42 Prefer git merge over squash.** Prefer `git merge` over `git squash`, unless the user explicitly asks for squash.
- **R89 Preserve unrelated changes.** Never revert or overwrite unrelated existing changes.

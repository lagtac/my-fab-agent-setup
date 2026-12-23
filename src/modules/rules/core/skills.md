# Skills

- **R55 Skill roots.** Skill roots: `~/.config/opencode/skills`, `~/.claude/skills`, and `~/.agents/skills`.
- **R56 Use npx skills to manage skills.** Use `npx skills` cli command to manage skills installed in `~/.agents/skills`.
- **R57 Run the skills audit before installing.** Run `python3 ~/workspace/projects/my-fab-agent-setup/scripts/skills_audit.py --check --require-advertised interface-review` to audit installed skills. Use it before installing a new skill. EXPERIMENTAL.
- **R58 On collision ask user to demote or reword.** On a `collision:` line, ask the user to demote (stop advertising) or reword one of the two skills.

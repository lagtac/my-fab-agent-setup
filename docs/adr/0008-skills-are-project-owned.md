# Skills are project-owned; the global layer denies all skills by default

**Status:** Proposed. Promote after the platform audit confirms skill permission behaviour.

Skill names are not tied to the global layer. The global configuration denies every skill by default; each project's configuration allows the skills it uses, and keeps its skills in its own project skills folder. We chose this so no new project silently inherits another project's skill set, while skills stay portable across platforms through standard discovery locations.

**Considered options:** Allow skills globally and let each project restrict them. Rejected: a new project inherits every installed skill by default, which hides the project's actual skill set and wastes context. Tie skill ownership to agents. Rejected: an agent is a model, prompt, and permissions; a skill is loadable instructions, linked to agents only through the skill permission.

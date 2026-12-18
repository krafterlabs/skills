---
description: Rules for authoring SKILL.md files and their evals
paths:
  - "plugins/*/skills/**"
  - "templates/**/skills/**"
---

# Authoring skills

Every skill follows the Agent Skills specification and lives at `plugins/<plugin>/skills/<skill>/SKILL.md`. The frontmatter must carry four things: a `name` equal to the folder, a `description`, a `license`, and a `metadata` map holding a quoted semver `version`. Bump `metadata.version` in the same change that alters the skill, so consumers can tell revisions apart.

The description is the only text the model sees when deciding whether to load the skill, so it has to do two jobs in one paragraph: say plainly what the skill does, and state explicit trigger conditions that begin with a phrase such as "Use when". It must be between 40 and 1,024 characters and must not contain angle brackets. A vague description makes the skill misfire or never fire, so write it from the user's point of view and name the concrete requests that should activate it.

The body opens with a single top-level title and then provides, in any order, three required sections: `When to use`, `Steps` and `Output`. The first narrows the triggers described in the frontmatter, the second gives the procedure in the order it should be carried out, and the third states exactly what the user should receive. Keep the file under 500 lines. When it grows, move depth into `references/`, executable helpers into `scripts/` and static templates into `assets/`, and link to them by relative path. Every referenced file must exist, and no reference may be absolute.

Each skill needs an `evals.json` beside `SKILL.md` with at least five prompts that should trigger it, three that should not, and two output quality assertions. The negative cases deserve as much care as the positive ones, since they are what stops the skill from over-triggering. Never loosen a validator check to make a skill pass; fix the skill instead.

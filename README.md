# Shubham Skills

A collection of independently installable Agent Skills for software development, content creation, and editable video production. One source tree supports multiple AI agents. Personal defaults and private project configuration are optional.

## Quick start

Install Node.js 22.20+ and Git, then select your skills and agents.

```sh
npx skills add shruko/shubham-skills -g
npx skills add shruko/shubham-skills --skill laravel-development -g -a codex
```

Omit `-g` to install in the current project. Restart your agent and ask it to use a named skill.

| Agent | Installation |
| --- | --- |
| Codex | `npx skills add shruko/shubham-skills -g -a codex` |
| Claude Code | `npx skills add shruko/shubham-skills -g -a claude-code` |
| Antigravity Desktop | `npx skills add shruko/shubham-skills -g -a antigravity` |
| Antigravity CLI | `npx skills add shruko/shubham-skills -g -a antigravity-cli` |
| OpenCode | `npx skills add shruko/shubham-skills -g -a opencode` |
| Amp | `npx skills add shruko/shubham-skills -g -a amp` |
| ChatGPT | Use the separately packaged Shubham Skills plugin (see below). Preserve legacy installations until migration is complete. |

For Antigravity plugins, use the separate native manifest and packaging instructions in [installation](docs/installation.md#plugin-packages). Actual ChatGPT plugin distribution requires the existing plugin management workflow.

## Skill catalog

| Area | Skills |
| --- | --- |
| Software | [Laravel development](skills/laravel-development/SKILL.md), [code review](skills/code-review/SKILL.md), [debugging](skills/debugging/SKILL.md) |
| Video | [Video editing](skills/video-editing/SKILL.md), [Reel cover](skills/instagram-reel-cover/SKILL.md), [YouTube thumbnail](skills/youtube-thumbnail/SKILL.md) |
| Content | [Carousels](skills/instagram-carousel/SKILL.md), [hooks](skills/viral-hooks/SKILL.md), [YouTube evergreen](skills/youtube-evergreen/SKILL.md), [repurpose and distribute](skills/repurpose-distribute/SKILL.md) |
| Education | [Course production](skills/course-production/SKILL.md), [HTML slides](skills/html-slides/SKILL.md) |
| Optional named profiles | [WinkSend writing](skills/winksend-writing/SKILL.md), [WinkSend build in public](skills/winksend-build-in-public/SKILL.md) |

Use your own brand, audience, language, and project settings. The video editor requires local tools and media. See its [setup guide](skills/video-editing/setup.md).

## Preferences and privacy

[Preferences](preferences/) contains optional communication, coding and design defaults. Follow [installation](docs/installation.md#personal-preferences) to merge them into existing global instructions. Project-specific rules belong in the project. Private content tracking belongs in your authorized spreadsheet or private workspace. Keep passwords, private links, customer data, personal data and business records out of Git.

## Update

```sh
npx skills check
npx skills update
```

Restart affected agents after updating. Existing editable projects keep their runtime pins and paths. See the [migration guide](docs/installation.md).

## Repository layout

- `skills/` — flat, independently installable skills, including locally bundled references.
- `preferences/` — optional global agent defaults.
- `docs/` — canonical shared design and contributor guidance.
- `integrations/` — provider-specific plugin manifests.
- `scripts/` — reference synchronization, packaging and security checks.
- `.husky/` — tracked pre-commit and pre-push security hooks.
- `tests/` — installation, dependency, security and video editing tests.
- `content/` — reusable public research and storyboard templates only.
- `work/` — ignored private local project workspace.

## Contribute

Run `npm ci` after cloning to activate the security hooks. Read [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md) and [SECURITY.md](SECURITY.md). Add skills under `skills/<name>/SKILL.md`; run checks and open a pull request. See [LICENSE](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.md).

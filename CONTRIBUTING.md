# Contributing

Add a skill at `skills/<skill-name>/SKILL.md`, with a lowercase kebab-case name and concise YAML description. Keep references and executable resources inside that folder. Document external tools, licenses and setup requirements. Avoid storing secrets or real business records. Use public synthetic examples.

Read [AGENTS.md](AGENTS.md), [SECURITY.md](SECURITY.md), and [installation](docs/installation.md). Run the shared reference check, tests, public-data scanner and provider packaging checks. After cloning, run `npm ci` to activate the tracked Husky security hooks. Open a PR with a clear summary and test outcomes. Preserve the existing third-party notices.

# Public repository data policy

Treat all repository files, Git metadata, issues, PRs, release artifacts and plugin packages as public. This applies to humans and every AI agent.

Never write, stage, commit, push, paste into an issue/PR, or package API keys, passwords, access or refresh tokens, session cookies, signing material, recovery codes, credential files, private URLs or IDs, personal contact details, customer data, nonpublic product details, financial records, analytics, private plans, unpublished drafts, transcripts or personal machine paths. Use synthetic examples, placeholders and public references. Keep private operational content in authorized private storage; keep secrets in a secret manager or local environment variables. Do not read unrelated secrets to conduct an audit.

Before every commit, inspect staged filenames and diffs for private data and run `python3 scripts/check_public.py`. Install the repository pre-commit and pre-push hooks with `npm ci` from the repository root. Husky installs the tracked hooks automatically. Before pushing, the hook scans new committed trees and their metadata. Use a GitHub noreply email for author and committer metadata. CI repeats the scan and runs a dedicated secret scanner. Never bypass, disable or weaken these checks to make a commit pass. Stop if a finding cannot be safely resolved. Automated scanning is heuristic; review the actual changes in addition to the checks.

If an exposure is found, disclose only the finding category and affected path privately to the maintainer. Revoke or rotate affected credentials immediately. Coordinate history removal with the maintainer and verify all access controls. Never publish sensitive values in remediation instructions.

Report security issues privately to the repository owner via GitHub's private vulnerability reporting if available.

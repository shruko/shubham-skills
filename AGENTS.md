# Maintaining Shubham Skills

## Mandatory public repository security

Read and follow [SECURITY.md](SECURITY.md) before any file change, commit, push, issue, PR or release. Never add secrets, private workspace identifiers, personal information, internal business data, private project records or real customer data. Use placeholders and authorized private storage. Run `npm ci` after cloning to activate the tracked Husky security hooks. Review staged changes and run the scanner; never bypass the hook or CI. These rules apply to Codex, Claude, Antigravity and every other agent.

## Canonical repository preflight (mandatory)

The repository is canonical for reusable skills and documentation. For live content operations, use the user's configured private tracker (for example the Content Studio Master Tracker in Google Sheets). Read existing IDs, versions and publication records before proposing or producing content. Update the existing private records only on evidence or user confirmation. Never commit private tracker data, links, identifiers, drafts, metrics or credentials. If access fails, report it rather than inventing a competing tracker. For other users, use their own configured private tracker.


Use [the canonical GitHub repository](https://github.com/shruko/shubham-skills) and the current local clone as the development checkout. Read [content strategy](docs/strategy.md) and the applicable skill before changing a workflow.

- For written WinkSend docs, lessons, blog posts, release notes, and other documents, use [WinkSend writing](skills/winksend-writing/SKILL.md). Use everyday English and check grammar. Keep course-production for its video curriculum and tracking work.
- Keep the editing workflow in [`skills/video-editing/`](skills/video-editing/) and use [$video-editing](skills/video-editing/SKILL.md) for editing. Use the relevant specialist skill for other production tasks and the [research](docs/research.md) and [planning](docs/planning.md) guides for editorial work. Keep skills independently installable.
- Keep operational research, projects and trackers in the private workspace. Keep reusable templates in the repository. Follow the [folder guide](README.md#where-things-go) and check the existing records before adding a topic.
- Follow the [brand guidelines](docs/brand-guidelines.md) and [carousel skill](skills/instagram-carousel/SKILL.md), including exact storyboard approval, individual slide generation when requested, and visual QA.
- Keep credentials, raw footage, transcripts, generated outputs, and project-only QA outside Git. Store fonts, sound effects, and reusable media in the [machine-local library](skills/video-editing/local-assets.md).

## Validate and sync

Keep shared brand and design sources in `docs/`. Run `python3 scripts/sync_shared.py` after changing them and commit the generated skill reference snapshots. Validate with `python3 scripts/sync_shared.py --check`. Check affected links, paths, skill metadata, and security rules. For editing changes, run:

```sh
python3 -m unittest discover -s tests
```

Generate the native HyperFrames sample showcase for browser and render verification. Check actual project-open and manual-edit support separately from unit tests. See [installation and validation](docs/installation.md).

Review the diff, preserve unrelated work, commit the intended files, and push without force. Reconcile changed skills with their regular installed copies in Codex and Claude, then verify both copies. Report any failed push or unverified refresh. Use the [installation guide](docs/installation.md) for separately installed bundles.

## Course-specific source of truth

For SEO Course 2027 and educational course production, use [course-production](skills/course-production/SKILL.md). The configured private Google Sheet is canonical for course tracking. Do not duplicate lesson status in Git. Store Drive files only if necessary in the authorized private workspace. General content tracking also uses a private tracker.

## Mandatory carousel typography gate (2026-12-04)

- Before any carousel cover or interior, fetch the latest canonical GitHub AGENTS, carousel skill, design director and typography library. An installed snapshot is not sufficient. If canonical access fails, disclose and stop final production rather than silently using stale rules.
- Audition two or three relevant curated pairings using the actual headline; choose and record family, exact weight/style, source, license, local file and intended role. Do not default repeatedly to Anton + Manrope. Lock one pair across the deck unless the user approves a change.
- Use actual licensed font files for every final carousel, including covers. Generate text-free artwork when needed, then composite exact typography with HTML/CSS or another deterministic renderer. Full ImageGen typography is concept-only, unless the user explicitly requests an approximate-font exception for that specific asset; never describe it as exact typography.
- Reuse the existing Content Studio Assets/fonts library (CONTENT_STUDIO_ASSETS override). If missing, acquire only required open-license fonts from official upstream, retain license/source and checksum, cache locally for reuse; no proprietary downloads without verified rights. Do not commit font binaries or add a competing asset library. Use the existing setup_assets.py workflow where supported; otherwise document the exact local acquisition in the project. If fonts or renderer are unavailable, report the blocker rather than silently substituting or delivering an approximate final.
- Before export verify font files, intended weights, glyph coverage (including ₹ and arrows), actual rendered font resolution (browser platform-font inspection or equivalent), no fallback/synthetic styles, no overflow, safe margins and phone-size readability. Record font pair, renderer and QA evidence in the existing production log. Do not mark final if any gate fails. A prompt containing a font name is not evidence of actual font use.

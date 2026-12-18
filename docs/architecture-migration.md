# Public repository architecture and migration

## Assessment

The original checkout contained 11 flat skills, 370 tracked files and 277 reachable commits. The flat skill layout already supports independent discovery. Preserve it. Video editing has pinned runtime dependencies, editable project contracts, caption presets, effects, setup scripts, a machine-local media library and native acceptance tests. Preserve these contracts and leave per-video files outside the repository.

The HTML slide skill contains a vendored third-party template library (gallery screenshots comprise most tracked large files) and Chart.js, each with an existing MIT notice. The local video skill directory also contained a large ignored runtime cache; distribution must use tracked files rather than copy the checkout recursively.

The initial history scan found historical private spreadsheet/Drive identifiers and private operational records. Git commit author metadata includes personal email addresses. A pattern scan is heuristic and does not prove that no credentials or personal data exist. Private research and project records were copied to ignored local storage before removal. The four CSV trackers exactly matched the existing authorized Google Sheets tracker (71 ideas, six versions, two empty logs); Google Sheets becomes canonical for operational records.

## Design

Keep one canonical flat skill tree, the shared document sources with generated local reference snapshots, optional opt-in preferences, provider-specific manifests sharing the `shubham-skills` identity and a small standard-library packaging script. Add Laravel development, code review and debugging as task-triggered skills. Existing branded profiles apply only in the appropriate user context. Keep all real project configurations, operational history, metrics, unpublished drafts and credentials out of public Git.

## Migration stages

1. Review current files, all reachable history, third-party notices, runtime manifests and installation entry points.
2. Remove private records and link identifiers from the public tree after checking the authorized tracker and preserving a private copy.
3. Add security instructions for every agent, local hooks, CI scanning, license and third-party notices. Configure server-side protection.
4. Add optional defaults and reusable development skills, make named content profiles opt-in, and keep HyperFrames unchanged.
5. Build and verify each provider's package independently, run portability checks in temporary projects, and exercise pinned video runtime acceptance when available.
6. Open a feature PR for review. Do not merge automatically.
7. After separate approval, prepare a clean root commit with the reviewed tree and a GitHub noreply author address. Keep a restricted backup only if required for recovery. Verify the new root in a temporary clone, then replace main with an explicit lease on the old ref. Delete obsolete remote branches/tags pointing at private history only after confirming they are obsolete. Reconcile other clones by fresh cloning, and request GitHub removal of cached references if necessary. Rotate any exposed credentials. Verify repository visibility and sharing before public release.

History removal changes every affected commit ID and invalidates references to old commits. It does not revoke credentials or erase copies outside the repository. Existing local edited video projects must remain in place. Do not make the GitHub repository public until review is complete.

## Audit evidence

The 102 shipped gallery screenshots and the template license match the bytes of the pinned upstream source archive. Original upstream files retain their notices. Local runtime caches and private files are excluded from packages by building from the Git index. Both tracker spreadsheets were verified owner-only in Drive. GitHub secret scanning and push protection have been enabled; non-provider pattern availability is controlled by GitHub.

The Skills CLI 1.11.0 smoke test installed all 14 skills individually into fresh disposable projects with six agent selectors. Antigravity CLI 1.6.0 validates the native archive and installs an extracted directory. Both providers now use the `shubham-skills` identifier. The legacy ChatGPT listing remains separate during migration.

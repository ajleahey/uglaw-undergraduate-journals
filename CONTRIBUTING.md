# Corrections and updates

The [searchable directory](https://uglaw.1jd.org/ugjournals/) is the published source
of truth. This repository is its shareable mirror and monitoring history.

Open an issue with the journal name, its official submission URL, what changed,
and the date you checked it. Reports of a changed page are leads for review,
not proof that a new deadline or eligibility rule applies.

For maintainers:

1. Read the journal's own current call and guidelines. Confirm outside-institution
   eligibility, graduation limits, the deadline's year and time zone, and any source conflicts.
2. Update the verified facts in the website's curated directory and record the actual
   editorial check date. Do not advance `checked_at` merely because an automated fetch succeeded.
3. Publish the website and its `ugjournals/journals.json` data file.
4. Run **Monitor journal sources** from the Actions tab, or wait for Monday's run.
   It will mirror the published data, preserve a new snapshot when facts change,
   and regenerate the README, full notes, and CSV.
5. Close review issues after their items have been addressed. The workflow does
   not close unresolved issues automatically.

Keep expired calls as clearly marked historical leads when useful. Do not assign
a year to an undated annual window. Classify a journal as rolling only when its
official rules say so. An after-graduation flag means a published route exists,
not that every graduate qualifies. Never replace source conflicts with guesses.

Publication types distinguish academic journals, law reviews, essay competitions
with publication, and short-form legal commentary. Each `routes` entry has its own
type and deadline. Preserve separate routes when an article call and a blog or
commentary window differ. CSV exports contain one row per route.

Record minimum grades exactly, including conditional rules for graded coursework.
`not_stated` and `not_recorded` are uncertainty labels, not evidence that no restriction
exists. Do not advance older records' editorial dates when adding other publications.

## Monitoring details

- Monday schedule: 13:23 UTC. GitHub scheduled jobs can be delayed; Actions shows
  actual executions. Public-repository schedules can be disabled after prolonged
  inactivity, so check the Actions tab periodically.
- `tracking/source-state.json` stores normalized visible-text fingerprints and response metadata.
  Full journal pages are not stored. Navigation, scripts, styles, and page footers
  are ignored to reduce noisy changes.
- `tracking/reports/` preserves dated observations. `tracking/latest.json` and
  `tracking/review.md` show the latest run. Re-running on the same UTC date updates
  that date's report; Git commits preserve earlier versions.
- A blocked page, timeout, or missing page is reported as unavailable, not as
  evidence of changed eligibility. A failed fetch does not replace a good baseline.
- `snapshots/` preserves curated data when its content changes. Snapshot filenames
  include an archive date and data fingerprint, so same-day revisions remain distinct.
- Weekly checks flag dated deadlines within 30 days, expired fixed calls, and
  records last editorially checked at least 60 days ago.
- There is at most one review issue per UTC date. Re-running will not reopen a
  closed issue. Unresolved issues from previous dates remain available for review.

Proposed direct data edits in pull requests must also be published on the website
before merging; otherwise the next mirror run restores the published website data.
There are no Cloudflare credentials or unrelated syllabus files in this repository.

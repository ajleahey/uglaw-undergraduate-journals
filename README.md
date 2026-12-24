# UGLaw Undergraduate Journals

## [Browse the searchable journal finder →](https://uglaw.1jd.org/ugjournals/)

**Use the [website](https://uglaw.1jd.org/ugjournals/) for search, subject and deadline filters, after-graduation eligibility, and downloadable results.**

This repository mirrors the undergraduate-journal resource for Drexel UGLaw seniors.
It preserves the list and its research history so students and faculty can share it,
suggest corrections, and see what changed over time.

- **23 journals** in law, public policy, ethics, humanities, and related research.
- Official sources last researched **2026-12-23**. Each record carries its own verification date.
- [Full journal notes](JOURNALS.md) · [All records as CSV](data/journals.csv) · [Structured JSON](data/journals.json)
- [Dated directory snapshots](snapshots/) · [Automated check history](tracking/reports/) · [Review alerts](https://github.com/ajleahey/uglaw-undergraduate-journals/issues?q=is%3Aissue+label%3Ajournal-review)
- [Suggest a correction](https://github.com/ajleahey/uglaw-undergraduate-journals/issues/new/choose)

## Journal list

Names below link directly to each journal's entry in the searchable website. A past
deadline is a lead for a future issue, not an open call. Post-graduation eligibility
is conditional; read the complete record and current official guidelines.

| Journal | Subject | Published deadline / window | Work submitted after graduation? |
| --- | --- | --- | --- |
| [Tulane Journal of Policy and Political Economy](https://uglaw.1jd.org/ugjournals/#tulane-policy-political-economy) | Law, Policy & politics, Ethics, Interdisciplinary | Last announced deadline: November 30, 2026 (passed) | Not confirmed |
| [National Undergraduate Law Review](https://uglaw.1jd.org/ugjournals/#national-undergraduate-law-review) | Law, Policy & politics | December 31, 2026, 11:59 p.m. Central Time | Not confirmed |
| [A Priori](https://uglaw.1jd.org/ugjournals/#a-priori) | Ethics, Humanities, Policy & politics | January 2, 2027 | Not confirmed |
| [Foundations](https://uglaw.1jd.org/ugjournals/#foundations) | Ethics, Humanities, Policy & politics | January 10, 2027 | Not confirmed |
| [Righting Wrongs: A Journal of Human Rights](https://uglaw.1jd.org/ugjournals/#righting-wrongs) | Law, Policy & politics, Interdisciplinary | January 10, 2027 | Not confirmed |
| [Wake Forest Undergraduate Law Review](https://uglaw.1jd.org/ugjournals/#wake-forest-undergraduate-law-review) | Law, Policy & politics | January 10, 2027, 11:59 p.m. — article proposals | Not confirmed |
| [Midwest Journal of Undergraduate Research](https://uglaw.1jd.org/ugjournals/#midwest-journal-undergraduate-research) | Interdisciplinary, Policy & politics, History, Humanities | January 15, 2027 | Yes; see conditions |
| [Amherst College Law Review](https://uglaw.1jd.org/ugjournals/#amherst-college-law-review) | Law, Interdisciplinary, Humanities | January 22, 2027, end of day | Not confirmed |
| [Meditations](https://uglaw.1jd.org/ugjournals/#meditations) | Ethics, Humanities, Policy & politics | January 22, 2027 | Not confirmed |
| [Prometheus Undergraduate Philosophy Journal](https://uglaw.1jd.org/ugjournals/#prometheus) | Ethics, Humanities, Policy & politics | January 31, 2027 | Not confirmed |
| [Proteus: The Rutgers Comparative Literature Undergraduate Journal](https://uglaw.1jd.org/ugjournals/#proteus) | Humanities, Ethics, Interdisciplinary | February 1, 2027, 11:59 p.m. | Yes; see conditions |
| [American Journal of Undergraduate Research](https://uglaw.1jd.org/ugjournals/#american-journal-undergraduate-research) | Interdisciplinary, Policy & politics, Humanities | No submission deadlines | Yes; see conditions |
| [Columbia Undergraduate Law Review — Print Journal](https://uglaw.1jd.org/ugjournals/#columbia-undergraduate-law-review) | Law, Interdisciplinary, History, Humanities | Fall 2026 closed; Spring 2027 call coming soon | Yes; see conditions |
| [Ethica](https://uglaw.1jd.org/ugjournals/#ethica) | Ethics, Humanities, Policy & politics | Published annual window: December 1–February 1 | Yes; see conditions |
| [John Jay Undergraduate Law Review](https://uglaw.1jd.org/ugjournals/#john-jay-undergraduate-law-review) | Law, Policy & politics, Interdisciplinary | Rolling review | Yes; see conditions |
| [Journal of Undergraduate Research and Scholarly Excellence](https://uglaw.1jd.org/ugjournals/#jurse) | Interdisciplinary, History, Humanities, Policy & politics | Always accepting submissions | Yes; see conditions |
| [Journal of Undergraduate Research in the Humanities](https://uglaw.1jd.org/ugjournals/#jurh) | Humanities, History, Ethics, Policy & politics | Student submissions reopen early 2027; date not announced | Yes; see conditions |
| [Penn Undergraduate Law Journal](https://uglaw.1jd.org/ugjournals/#penn-undergraduate-law-journal) | Law, Interdisciplinary, History | 25th issue advertised as open; current deadline unconfirmed | Yes; see conditions |
| [Pi Sigma Alpha Undergraduate Journal of Politics](https://uglaw.1jd.org/ugjournals/#pi-sigma-alpha-journal) | Law, Policy & politics | Rolling; March 5 spring cutoff and September 15 fall cutoff | Yes; see conditions |
| [Reinvention: an International Journal of Undergraduate Research](https://uglaw.1jd.org/ugjournals/#reinvention) | Interdisciplinary, Policy & politics, Ethics, Humanities | Core submissions open; no closing date listed | Yes; see conditions |
| [Stony Brook Undergraduate History Journal](https://uglaw.1jd.org/ugjournals/#stony-brook-history) | History, Humanities | Rolling submissions | Not confirmed |
| [Undergraduate Law Review at Florida State University](https://uglaw.1jd.org/ugjournals/#fsu-undergraduate-law-review) | Law, Policy & politics | Semester-start submissions; exact deadline not posted | Not confirmed |
| [Virginia Tech Undergraduate Law Review](https://uglaw.1jd.org/ugjournals/#virginia-tech-undergraduate-law-review) | Law, Policy & politics | Submission form available; no closing date stated | Not confirmed |

## Keeping it current

A GitHub Actions workflow runs **every Monday at 13:23 UTC** and can also be run
manually. It pulls the [published website data](https://uglaw.1jd.org/ugjournals/journals.json), preserves
changed directory snapshots, checks the cited source pages, and records a dated report.
It opens a review issue when it finds changed or unavailable pages, deadlines within
30 days, expired dated calls, or research older than 60 days.

**An automated fetch is not editorial verification.** Source fingerprints and HTTP
results do not prove a journal is accepting submissions. The workflow does not guess
new deadlines or advance any journal's `checked_at` date. Full source articles are not
archived; the tracker stores fingerprints and basic response metadata.

The 1jd.org website is the published source of truth. Verified corrections are applied
there first and then mirrored here. GitHub issues are the review queue; the workflow
does not automatically close them. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Reproduce locally

Python 3.11 or later; no third-party packages required.

```sh
python3 -m unittest discover -s tests
python3 scripts/build_directory.py --snapshot
python3 scripts/check_sources.py
```

The first command tests monitoring and validation. The second rebuilds this README,
the full notes, CSV, and a dated snapshot. The third checks public submission pages;
add `--sync` to refresh the mirrored data from the website first. Publishing review
issues is a separate step used by the GitHub workflow.

# Pilot validation

Local Django test suite: **9 tests passed** with SQLite.
- All 19 section routes and instructor pages render successfully.
- Cross-student and cross-teacher record isolation; student denied teacher routes; CSRF enforcement.
- Independent drafts and stale-revision rejection.
- Signing, linked addendum and original signed snapshot retention.
- Pause, submit, reopen and reset transitions.
- Versioned publishing without overwriting existing student work.
- Roster preview/confirm, student-session revocation, scoped class deletion.
- Server-generated PDF, including export audit, with instructor notes absent from student HTML.

Additional checks:
- Django system check passed; no pending migration detected.
- Static file collection and JavaScript parsing passed.
- Compose YAML parsed; only application port published, database private.
- An exported demo PDF opened via Poppler; seven pages, all core section headings, no private role-play notes.

Not validated in this workspace: Docker/Compose runtime, PostgreSQL integration, actual visual layout or Playwright browser interactions (Chromium executable was unavailable and the download was blocked), class-sized load, backup restoration, actual Chromebook screen/keyboard experience. Run those checks on the private homelab before using this with students. The included browser smoke test is intended for a disposable dev database.

The first deploy should use synthetic data and loopback only.

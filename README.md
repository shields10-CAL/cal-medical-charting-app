# CAL Clinical Charting — homelab pilot 0.1.0

A browser-based simulated general inpatient EHR for CAL Health Sciences students. Original medical charting workflow, not the separate CAL Dental Charting project.

**Fictional data only. Not a clinical product or classroom-ready release.** No real patient data, real prescriptions, actual orders or diagnostic decision support.

## Quick start: Tobin's Debian homelab

The app uses Django, PostgreSQL, Gunicorn, server-rendered HTML and WeasyPrint. The database has no published host port. This bundle is self-contained source, ready to commit to a new Git repository.

Extract the ZIP to a new directory (it contains the top-level `cal-medical-charting/` folder). On your server:

```bash
cd /containers/stacks/cal-medical-charting
./init-env.sh
rdocker compose up -d --build
rdocker compose ps
rdocker compose logs --tail=80 app
curl -fsS http://127.0.0.1:8790/healthz
rdocker compose exec app python manage.py createsuperuser
```

Use an instructor username and a unique strong password when prompted. There is **no default account**. The `rdocker` command assumes your existing rootless Docker alias; otherwise substitute `docker`.

Seed optional fictional cases and a two-person demo class (replace `YOUR_USERNAME`):

```bash
rdocker compose exec app python manage.py seed_demo YOUR_USERNAME
```

### Access the pilot

The default host binding is loopback-only (`127.0.0.1:8790`). From your trusted workstation, open an SSH tunnel:

```bash
ssh -N -L 8790:127.0.0.1:8790 tobin@10.0.20.10
```

Visit http://127.0.0.1:8790 and sign in. Do not expose this port publicly; don't use a real school roster in your homelab.

For LAN testing later, prefer your existing Caddy HTTPS reverse proxy and keep the container host port bound to loopback. Add the exact new hostname to `DJANGO_ALLOWED_HOSTS`, add the exact HTTPS origin to `DJANGO_CSRF_TRUSTED_ORIGINS`, and set `DJANGO_SECURE_COOKIES=1` and `DJANGO_TRUST_PROXY=1` **only** when the trusted reverse proxy terminates HTTPS and strips untrusted forwarded headers. Ensure your proxy, DNS, VLAN rules and nftables policy restrict this service to authorized trusted clients. If instead temporarily publishing on the server IP for synthetic testing, set `BIND_IP` to the server IP, include that IP in allowed hosts, and create a narrowly scoped firewall allow rule; HTTP on a LAN exposes credentials and is not classroom-safe.

### First run walkthrough

1. Open Teaching dashboard. Create a class or use the demo.
2. Create a student or import the included CSV. Preview first; confirm to commit.
3. Open a case, fill selected starting sections, save the template, and enter optional instructor-only notes. Publish to a class.
4. On the intended learner browser, sign in as instructor, open that class and choose **Start session** beside the learner. Your staff session ends and a new student-only session starts. No student passwords or shared classroom code.
5. Navigate a patient, fill intake, history, ROS, objective exam, vital signs, SOAP or other sections. Drafts autosave after a short delay; explicit save is available. Wait for the server-confirmed saved state before navigating.
6. Sign a section, then use an addendum for a correction; original signed snapshots persist. Export a PDF independently of submission.
7. Sign out and return as instructor; review the chart, audit committed changes, pause/reopen or reset it. Reset archives the former attempt and creates a fresh copy of the original published starting template.
8. Repeat as the second student and verify independent work and permission boundaries.

## What this release implements

- Authenticated staff, class-scoped roster, validated preview/confirm CSV import; student browser handoff and revocation.
- Shared master cases, duplication, private teaching notes, independent immutable published versions and isolated student copies.
- All 18 charter module areas are represented (19 navigation sections because ROS and objective physical exam are separate). Full Appendix A ROS coverage; structured and free text clinical fields. Secondary modules use deliberately simple text fields.
- Explicit/automatic persisted saves, stale-version checks, signed section snapshots, addendum history, chart submission, teacher pause/reopen/reset, deletion confirmation, audit log.
- Current-chart PDF including starting data, drafts, signatures, corrections and all 19 sections, excluding instructor-only notes.
- Private database, persistent named volume, no external JS/fonts/APIs. Non-root application process, no initial hard-coded secrets, CSRF/auth scope controls.

## Known limitations — pilot, not classroom release

- Teacher-mediated student access is a provisional classroom workflow: teacher must sign in on the intended browser, authorize the student, then sign in again when needed. Revocation invalidates subsequent requests; test classroom practicality before rollout. Login throttling is IP-based (15 failures in 10 minutes), so a shared reverse proxy can affect multiple staff users.
- Student roster identities are fictional; full identity management, editable individual enrollment, advanced teacher sharing controls, selective publication UI, student-view sandbox preview, archival/retention workflows and separate submission snapshots need iteration.
- Secondary modules are first-pass text forms, not repeatable observation rows, lab tables, attachments or a real orders system. Imaging report text is supported; protected image upload/display/export and historical provider-record authoring are deferred.
- Addenda preserve the signed prior snapshot and edit its copied values; the UI does not yet model distinct timestamped entries for each observation. Signed data is append-only through the ordinary app, not tamper-proof at the DB administrator level.
- Clinical labels, pain scale choices, structured units and all secondary fields require instructor review. There are no clinical alerts or auto-grading. Browser and SQLite tests are development-level; complete PostgreSQL/Compose, backup/restore, real Chromebook and concurrent classroom testing on your homelab.
- This version exports all sections (including unrecorded data); refine pagination and report compactness based on actual student submissions.

## Operations

```bash
rdocker compose ps
rdocker compose logs -f app
rdocker compose up -d --build     # after updating source; migrations run on startup
rdocker compose stop             # preserves named volume
```

Do **not** use `rdocker compose down -v` unless intentionally destroying the database. Keep .env private (0600); never commit secrets, actual rosters, database dumps or exports.

Backup a consistent PostgreSQL dump to your protected backup workflow:

```bash
umask 077
rdocker compose exec -T db pg_dump -U chart -d chart -Fc > "clinical-chart-$(date +%F).dump"
```

Confirm the dump is nonempty and restore-test into an isolated database/stack before relying on it. Keep a corresponding private .env backup separate from Git; check backup retention before using school identities.

## Local development

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
DJANGO_DEBUG=1 python manage.py migrate
DJANGO_DEBUG=1 python manage.py createsuperuser
DJANGO_DEBUG=1 python manage.py seed_demo YOUR_USERNAME
DJANGO_DEBUG=1 python manage.py runserver 127.0.0.1:8765
python manage.py test
```

The default dev SQLite file is ignored by Git. The container uses PostgreSQL. For Playwright smoke testing, install Playwright and Chromium, seed a disposable teacher with the username `pilot-admin`, then set `TEST_PASSWORD` and run `python tests/browser_smoke.py`. Optional `CHROMIUM_PATH` points to an installed Chromium executable; use a disposable DB because the smoke test changes the demo chart.

## Source organization

- `config/`: settings, URL root, WSGI.
- `chart/models.py`: scoped persistence and revision history.
- `chart/fields.py`: clinical schema; instructor review and future module definition changes.
- `chart/views.py`: server-checked actions, student access, templates, PDF.
- `chart/templates/chart/`: original interface and export.
- `chart/static/chart/`: small local CSS and vanilla JS.
- `chart/tests.py`, `tests/browser_smoke.py`: automated tests.
- `docs/`: charter and pilot decisions.


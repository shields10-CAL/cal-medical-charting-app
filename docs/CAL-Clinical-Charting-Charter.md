# CAL Clinical Charting — Project Charter

**Version:** 0.2 — homelab pilot and implementation baseline  
**Date:** December 30, 2026  
**Status:** Development authorized; fictional-data homelab testing first, classroom release pending validation  
**Working title:** CAL Clinical Charting (name subject to approval)  
**Proposed ownership:** Health Sciences instructor — instructional and clinical content; CAL computer science instructor/developer — technical design and implementation

## 1. Mission and enduring philosophy

CAL Clinical Charting is an intranet-hosted, browser-based simulated electronic health record (EHR) for junior and senior Health Sciences students at the Center for Advanced Learning. It gives learners authentic experience interviewing patients, recording clinical data, interpreting the information they have collected, and composing coherent patient documentation in a professional environment.

**Our enduring philosophy is high-fidelity simulation with surgical simplification.** We will preserve the language, structure, documentation conventions and professional habits that make a real EHR meaningful, while deliberately removing complexity that does not support the learning objectives. The application should feel familiar to a student who later encounters Epic, PointClickCare or another professional EHR in the workplace—not because it copies a proprietary interface, but because the underlying clinical workflow is recognizable.

The project succeeds when students feel they have practiced with a real-world clinical tool rather than merely completed a digital worksheet. Realistic does not mean comprehensive. Every feature must earn its place by supporting patient interviewing, documentation, clinical reasoning or an authentic record-management habit.

### Non-negotiable design principles

- **Authenticity over imitation.** Use real medical terminology and recognizable chart conventions; create an original visual identity and interface. Do not copy vendor branding, layouts, screenshots or proprietary assets.
- **Simplify the software, not the medicine.** Keep the distinctions between patient history, present illness, review of systems, physical examination, assessment and plan. Remove administrative clutter and unnecessary clicks, not important concepts.
- **Sandbox first.** The EHR is a persistent practice environment, not a rigid assignment-delivery platform. Teachers direct activities using patient cases and external instructions.
- **Clinical thinking belongs to the student.** The application records and organizes work; it must not diagnose a patient, generate a student's clinical assessment or prescribe a plan.
- **Professional documentation habits.** A named author, dates, signatures, corrections and addenda matter. Students should learn accountability without punitive or confusing software behavior.
- **Flexible support, consistent workflow.** Novices and advanced learners use the same charting environment. Teachers control case complexity and how much information is present at the outset.
- **Accessible and efficient.** A modern, responsive, keyboard-friendly interface must work comfortably on low-spec managed Chromebooks without requiring installation, a touchscreen or a powerful graphics processor.
- **Educational simulation only.** All clinical records are fictional; the system is neither a clinical service nor a replacement for a production EHR.

## 2. Learners, setting and intended outcomes

The initial audience is 11th- and 12th-grade students in Health Sciences Applications and Practices (Apps & Pracs), a course that develops both interpersonal and technical healthcare skills. Many are first-year Health Sciences learners who are concurrently developing medical terminology knowledge. The design should be suitable for future certified medical assistants (CMAs), other medical assistants, RNs, EMTs, physicians and allied health professionals. The initial goal is transferable practice, not mapped certification, licensure or clinical credentialing requirements.

The clinical setting is a general hospital inpatient chart. Emergency department and long-term care are relevant contexts for cases, but separate department-specific workflows are not part of version one. Students work with one patient per encounter, while their personal workspace may contain multiple fictional patients. The initial activity is an individual encounter, not a full simulated shift or team-managed patient.

A successful learner can:

- Conduct a professional, comfortable patient interview and understand why particular questions are asked.
- Capture demographic details and chief complaint; distinguish a patient's past medical and surgical history from the current presenting problem.
- Collect subjective information and perform a structured review of systems (ROS); recognize that a patient report is not the same as an objective finding.
- Measure and document vital signs, then record teacher-provided physical examination findings accurately, without representing unperformed assessments as personally performed.
- Organize relevant findings, including smaller details that might otherwise be overlooked, and produce coherent clinical writing using appropriate terminology.
- Compose a SOAP note: Subjective, Objective, Assessment and Plan. Assessment includes reasoned provisional diagnoses and the plan identifies appropriate hypothetical next steps in the educational scenario.
- Sign and correct documentation, navigate a patient chart and export the complete record for instructor review.

## 3. Instructional model: flexible practice, not locked assignments

The master patient library is the primary instructional lever. Each reusable patient template can contain a complete prior history, selected information or a nearly empty chart. Teachers determine what is already documented, what must be collected from a role-playing patient, what examination findings will be supplied verbally, and what students are expected to document. The teacher's activity instructions and rubric may remain in Google Classroom or be delivered in class.

A case is static during the encounter. The chart can contain prior entries from fictional healthcare professionals and intentionally blank fields for students to collect. Deliberate contradictions, false historical entries, live deterioration, new findings pushed into a running encounter and multiple users charting in the same record are not required.

### Illustrative learning activities

- **Patient onboarding:** Begin with an empty or minimally populated record. Interview the patient and document demographics, chief complaint, allergies, medications and relevant history.
- **Subjective versus objective:** Provide a completed intake and past history. Students conduct ROS interviews, measure vitals, and enter supplied physical examination findings in the correct sections.
- **SOAP documentation:** Provide the structured chart data. Students synthesize it into their own coherent subjective and objective summaries; write their own assessment and plan.
- **Comprehensive summative:** Give the student a new case with only the necessary starting information. The student independently collects interview data, records observed vitals and supplied findings, and completes a full SOAP write-up and patient chart.

These are examples, not four mandatory software modules or prerequisites. A typical instructional unit is approximately two class periods. The teacher may repeat, resequence, shorten or expand activities. More advanced cases can require richer history, more detailed findings and independent synthesis; beginner cases can contain more prefilled information and fewer required tasks without changing the core EHR.

### Assessment and feedback decisions

- Formative attempts are unlimited; students need not pass a formative before accessing a summative. Task order is not graded or enforced.
- No automated grades, live answer checking, diagnostic decision support, assessment generation or required correctness gate in version one.
- Any optional instructional feedback occurs only after explicit submission, never while the student is charting. A future or limited formative-only terminology review may flag spelling, obvious terminology errors or teacher-approved wording suggestions as notes for review; it must not imply clinical correctness, invent facts or repair student prose automatically.
- Missing documentation is distinguishable from an explicitly negative finding, a documented unknown and a teacher-identified incorrect response. Do not mark blank fields as normal or infer clinical findings. Correctness and coherent writing are assessed manually by the instructor.
- Technical validation (for example, a malformed date or invalid numeric format) may prevent corrupt data. It is not a clinical hint. A clinical safety alert policy is undecided and is not a release dependency; defer clinical alerts until reviewed by the Health Sciences instructor.
- Students can export a current chart at any stage. A teacher may reopen a submitted encounter for revision; reopening does not unlock signed records for direct alteration.

## 4. Patient library and encounter lifecycle

The application maintains a single, reusable master library shared by authorized Health Sciences teachers, with independent class cohorts and student workspaces. A template represents a fictional patient and a defined starting record; a student chart is a separate, mutable copy or materialized snapshot of that template. The template is never changed by student charting.

1. **Build a case.** A teacher creates or duplicates a fictional patient, fills only the desired fields, adds prior notes/results, and reviews the student-facing starting chart. Optional instructor-only materials contain role-play answers, the intended diagnosis, exam findings and teaching notes; those materials are not included in the student-facing chart or exports.
2. **Publish.** The teacher selects the intended class or students. Newly available cases appear in the student's workspace on login/refresh, without silently replacing existing student work. A teacher may keep drafts unpublished.
3. **Practice.** The student opens an assigned patient, interviews a peer or uses case details, performs appropriate skills, and documents the encounter. Students may keep multiple patient charts, but chart independently in one encounter at a time.
4. **Save and sign.** Draft changes persist across browser refresh or session interruption. A signed entry becomes read-only; a later correction or addendum is a new linked record preserving the original, author, timestamp and reason.
5. **Export and review.** Students download the complete chart portfolio; the instructor reviews it in Google Classroom or the teacher dashboard. An optional explicit submission state captures a reproducible record version, independent of downloading a PDF.
6. **Repeat or reset.** A teacher can pause/resume an encounter, reopen submitted work or explicitly reset a patient to the original starting version. Reset should preserve an instructor-accessible previous attempt and audit event unless the class is explicitly deleted.

Template edits create a new version for subsequent distributions. They do not modify already started charts. Teachers may duplicate shared cases to customize them without changing the shared original. Student-created patient records and direct student authoring of role-play cases are possible later extensions; the first release must make teacher-driven case creation easy.

## 5. Version one clinical chart

The student-facing chart should use realistic headings, structured responses where useful and free text where clinical judgment or narrative is needed. A fixed patient banner and a clearly organized chart navigation should maintain context while moving among modules. Patient identifiers are fictional; clinician and learner names distinguish authors.

The 18 essential clinical modules selected by the Health Sciences instructor are grouped below. Each is in the eventual V1 scope; the initial prototype may implement a focused subset before the classroom-ready release.

- **Intake and history:** Patient demographics and intake; chief complaint and history of present illness (HPI); allergies; medical and surgical history; medication reconciliation.
- **Subjective and objective assessment:** Vital signs; pain assessment; head-to-toe assessment; activities of daily living (ADLs); fall risk assessment; skin and wound assessment. Within head-to-toe assessment, ROS and physical examination must be separate views or unmistakably distinct sections.
- **Clinical record review:** Laboratory results and diagnostic imaging. Display fictional, teacher-supplied values, reports and authorized educational assets; clearly differentiate historical from current encounters.
- **Clinical documentation and planning:** Clinical notes (especially SOAP); care plans; provider orders; patient education; discharge documentation. These are simulated records and plans, not actionable clinical instructions or real orders.

The medication administration record (MAR) and intake/output are deferred. SBAR handoff reports were specifically excluded from the initial curriculum. No real medication administration, prescriptions, clinical orders or automated diagnoses are issued by the system.

### Required documentation fields from existing teaching materials

The supplied Patient Assessment / SOAP Notes worksheet (six pages) and Patient Builder (two pages) constitute the minimum field coverage. Additional essential modules above supplement these artifacts; they do not replace them.

- **Patient identity and intake:** Patient name, date of birth, sex, pronouns, chief complaint, allergies, medications including OTC products and supplements, vaccination status, smoking status and amount/frequency, alcohol use and amount/frequency.
- **History:** Family history (including major illnesses in relevant immediate family), occupation, marital status, social-history notes, current/known diagnoses, prior medical history as applicable, and previous surgeries. Display established diagnoses separately from current presenting concerns and new provisional diagnoses.
- **Review of systems / subjective:** HEENT (head, eyes, ears, nose, throat), neck, cardiovascular, lungs/respiratory, gastrointestinal, genitourinary, skin, neurological and musculoskeletal. Include every question listed in Appendix A and a free-text field for additional symptoms or related comments for each system.
- **Pain:** Rating on the instructor's existing 1–10 scale, location, description, duration, onset and aggravating factors. Confirm how to represent no pain (including whether to allow 0) with the teacher; do not silently change the source scale.
- **Physical examination / objective:** Distinct documented findings for the same nine body-system groups. Do not auto-copy ROS responses into the physical examination. Students enter supplied findings or actual observations appropriate to their skills.
- **Vitals:** Temperature, pulse, respiratory rate, blood pressure (systolic/diastolic), oxygen saturation, height and weight, with units and timestamps. Allow explicit not obtained/not assessed states. Students may collect actual practice vitals but attach them only to the fictional case and avoid recording real patient identities.
- **SOAP note:** Four independent free-text sections for the learner's own writing: Subjective, Objective, Assessment and Plan. The current summative worksheet requires two provisional diagnoses and a plan for one symptom plus both diagnoses. These requirements are instructional expectations for that activity, not global validation rules for every sandbox encounter.

Structured responses should support patient reports such as yes/no/unknown/not asked, and clinical observations should permit not assessed or not provided where appropriate. The exact wording, clinical terminology, units, choice lists and treatment of missing fields need instructor review. Preserve the source questions as understandable interview prompts without turning the interface into a simplistic questionnaire.

## 6. Student-facing product experience

A professional chart may use a patient directory, persistent patient banner (fictional name, identifier, DOB/age and recorded allergy status), a concise navigation area and a main clinical work area. Organize related data into readable sections, with existing documentation and timestamps available for review. The visual treatment should be original, restrained and modern: clinically appropriate density, accessible typography, neutral colors, clear controls and meaningful status indicators.

- Prioritize intake, history, ROS, examination, vitals and SOAP over secondary modules during early prototyping. A chart overview should support navigation, not substitute for clinical judgment.
- Clear draft, saved, signed, corrected, paused and submitted states. Favor explicit sign/save controls with autosaved draft recovery; never display success until the server confirms a write.
- Present patient-reported versus observed information side by side or in clearly labeled sections where useful. Do not conflate subjective symptoms with examination findings.
- Use native labels, logical focus order, visible keyboard focus, adequate contrast, semantic headings and tables, accessible dialogs and status text that is not color-only. Support zoom, touchpad and keyboard use.
- Keep dense charts readable on a representative 1366 × 768 Chromebook. Test smaller effective browser viewports and zoom; avoid page-wide horizontal scrolling except within a specifically labeled data table where necessary.
- No unnecessary pages, dashboard widgets, animation, external fonts, proprietary imagery, game mechanics or heavy frontend bundles. Load large imaging assets only when needed.

## 7. Teacher experience and data ownership

Initially one Health Sciences teacher will use the application. The architecture supports multiple authenticated teachers in the future, each with separate classes and authorized access to the shared library.

- **Classroom management:** Create, rename, archive or delete cohorts; import rosters via validated CSV; preview/import with duplicate and malformed record handling. A student belongs to a class-specific identity, not a longitudinal cross-course medical or academic record.
- **Scenario builder:** Create, edit, duplicate, preview, publish and distribute patient templates. Prefill individual fields or entire sections; preserve unpopulated areas; attach fictional historical findings and authorized images. Distinguish student-visible data from instructor-only case materials.
- **Student oversight:** View each student's chart and last saved activity/progress in near real time, without suggesting competency scores. Pause, resume, reset and reopen individual records with clear scope and confirmation. Provide a safe student-view preview that never changes a real student's work.
- **Audit capability:** Inspect chart changes and signed versions, corrections/addenda, template distributions, reset/reopen actions, exports and timestamps. Restrict viewing to authorized staff. Capture meaningful committed changes rather than every keystroke.
- **Sharing:** Share patient templates between teachers; authorized teachers duplicate them for private customization. Separate classroom membership and student records even when templates are shared.
- **Retention:** Keep active student records and historical work indefinitely until explicit class deletion. A confirmed class deletion removes associated roster identities, workspaces, encounters, drafts, signed records, attempts, associated attachments and audit events. Shared library templates survive; do not cascade deletion across another teacher's classroom. Backup copies age out according to CAL-approved retention and must not silently resurrect deleted classes.
- **Grading:** Manual review and Google Classroom are sufficient. No automated scoring, answer-key discrepancy reports, grading analytics or cohort competency dashboards.

### Student identification — unresolved design decision

The instructor declined Google school account authentication, individual student credentials and classroom access codes. Students nevertheless need reliable attribution for signatures and to resume their own work without seeing another student's chart. Do not use unauthenticated roster selection as the sole security boundary.

Pilot implementation approach: an authenticated teacher authorizes the intended student's browser from the class roster. The teacher session ends immediately, and the server issues a new opaque, expiring student session cookie. A fresh handoff or explicit revocation invalidates the earlier student session. No student credentials, shared classroom code or unauthenticated roster picker are required. For initial testing this is a provisional workflow; evaluate the practicality of authorizing and resuming sessions on managed Chromebooks before classroom adoption. Staff accounts always require authentication.

## 8. Export and grading artifact

The downloadable PDF is the complete current patient chart formatted as a streamlined assessment portfolio, not an exact replica of a clinical record printout. Include student identity/cohort, fictional patient identifiers, case and starting-template version, encounter and export timestamps, all clinical sections, values/units, notes, prior record context, relevant images/results, signatures and corrections/addenda. Label prepopulated or prior documentation distinctly from student-authored entries; clearly mark drafts and unrecorded fields.

A PDF can be generated by the student or authorized teacher at any time, including an incomplete chart. Export is separate from signing, submitting or locking the chart. Produce the PDF server-side from persisted data, not screenshots; it should be legible, accessible to read, consistently paginated and suitable for manual submission in Google Classroom. The teacher may regenerate the PDF and explicitly reopen work for revision. No answer key, private role-play information, other students' records or internal audit log is included in the student portfolio.

## 9. Recommended technical architecture

Use the same established architectural direction as the separate CAL Dental Charting project, confirmed by reviewing its architecture document, application dependency manifest, Compose file and preview README. Its current main platform uses Django, PostgreSQL, server-rendered pages, Gunicorn and WeasyPrint. Reusing that direction reduces maintenance and deployment variation between CAL's training applications; do not assume the dental preview is production ready or copy its domain-specific data model.

### Stack recommendation (provisional until prototype validation)

- **Python / Django:** A supported Python release and patched Django LTS, matching the dental stack where compatible. Use Django's forms, ORM, migrations, sessions, authorization and tests in a modular monolith. No separate frontend API server.
- **PostgreSQL:** One internal database for the application. Relational integrity, transactions and concurrent writes fit multiple student charts and audit events. SQLite may be used for disposable local development; acceptance testing uses PostgreSQL. Pin supported, patched versions at implementation rather than blindly copying old pins.
- **Frontend:** Django templates, semantic HTML, CSS and small vanilla JavaScript modules. Use limited asynchronous endpoints for autosave and progress refresh; no Node runtime, SPA build chain or large client-side framework unless evidence warrants one.
- **PDF and media:** WeasyPrint with a dedicated server-rendered report template, bundled fonts and authorized internal assets. Use a restricted resource fetcher; no arbitrary external URLs. Pillow for validated educational JPEG/PNG uploads if needed for imaging. V1 does not require PACS/DICOM integration.
- **Production deployment:** Gunicorn WSGI behind CAL's trusted intranet reverse proxy. Docker Compose with two principal containers (application and database), private durable volumes for database and media, health checks, documented initialization and repeatable migrations. Use non-root containers and rootless Docker for home-lab staging where appropriate.
- **Source and testing:** Git repository with documentation, dependency lock/pins, synthetic fixtures and tagged releases. Django unit/integration tests and Playwright Chromium browser tests. Run basic tests against actual CAL Chromebook hardware and PostgreSQL before pilot.

This is an all-in-one application, not literally a single process: the dedicated database is the only required companion service. Avoid Redis, Celery, Kubernetes, separate services, external APIs and cloud dependencies unless testing establishes a real reason. The app must function without internet after installation.

### Conceptual data model

Define stable, class-scoped student identities and teacher permissions. Use separate logical modules for accounts/cohorts, case library, encounters, clinical charting, reporting and instructor controls.

- Teacher → authorized classes and shared/template permissions; Class → roster identities and allowed template versions.
- PatientTemplate → immutable published TemplateVersion(s) → starting sections, historical records and instructor-only case materials.
- StudentWorkspace → independent PatientChart(s) referencing the original template version → Encounter(s) → structured histories, observations, results, clinical notes and plans.
- ChartEntry → draft/revisions → SignedEntry; Correction/Addendum references the original signed version. AuditEvent links actor, chart, action, server timestamp and appropriate change detail.
- SubmissionSnapshot (if enabled) captures a chart version for reproducible review; export artifacts are generated from an authorized version. Attachments are private opaque identifiers, linked to the owning scope.

Use foreign keys and explicit status transitions. Enforce all authorization server-side, including direct record identifiers and files. Use optimistic version checks or transaction locking to prevent stale tabs, concurrent saves and resets from overwriting data. Never store the canonical chart only in browser storage.

## 10. Deployment, safety and operational requirements

The first deployment is on the developer's private homelab for initial testing, not the CAL school network. The pilot will use synthetic patients and synthetic student identities only. CAL classroom deployment remains a separate readiness decision. The eventual application runs on CAL's school intranet and is not publicly exposed. Students do not need access from home or tablet support. Use synthetic data exclusively in home-lab development and staging; use CAL rosters only in an approved school deployment. Fictional patient data does not remove the need to protect student identity, submissions and educational records.

- Restrict network access to authorized school networks; database ports are never exposed to student devices. Use trusted HTTPS for classroom use, secure/HttpOnly cookie settings, valid hosts, CSRF protections, disabled debug mode and no default credentials. Configure firewall/reverse proxy and certificates with CAL IT.
- Authenticated staff accounts use strong passwords, appropriate privileges and rate-limited sign-in. Teacher-only routes, exports, answer materials and deletion functions must be denied to student sessions regardless of URL guessing.
- Validate input and files, escape untrusted text, cap upload sizes and file dimensions, store media outside public static directories, check ownership before access and avoid storing real patient information. Do not pass student information to external AI or third-party services.
- Run with least privilege, keep secrets out of Git/logs, pin dependencies, apply maintenance/security updates, and require explicit typed confirmation for destructive actions. A class reset/delete must invalidate affected sessions and prevent in-flight writes from restoring removed records.
- Back up the database and related media coherently to a protected location, test restoration into an isolated environment, and document upgrades, recoveries and backup retention. Ordinary redeployments must not erase records. Avoid putting actual rosters, cases containing sensitive information, exports or passwords in source control.
- Timestamp changes using server time with an explicit timezone in reports. Keep audit data appropriately restricted and append-only through application workflows; it is not a legal medical-record signature or a guarantee of tamper-proof storage.
- Proposed pilot performance target: a representative 30-user concurrent chart/save/export exercise, with no cross-student access, lost writes or corrupted reports. Test typical class browsing and save responsiveness on managed low-spec Chromebooks; refine measured performance thresholds with CAL before release.

### 10.1 Homelab pilot implementation

The initial build is a distinct medical-charting application, not the dental charting app or its odontogram prototype. Use Django, PostgreSQL, server-rendered HTML/CSS with vanilla JavaScript, Gunicorn and WeasyPrint in a two-service Docker Compose stack. Retain the simple modular architecture and a persistent private database.

Deploy as a separate rootless-Docker stack on the Debian homelab. Default to a loopback-only host port (8790) and access through an authenticated SSH tunnel for first testing. Do not change existing dental or media services or open a public port. Secrets are generated locally; the teacher account is created interactively. A later trusted intranet reverse proxy must use HTTPS and restricted network access.

The first pilot provides a teacher dashboard, class roster and CSV preview/import, reusable fictional master cases and versioned publication, student-specific chart copies, structured ROS separated from objective examination, core documentation and simplified secondary modules, draft saves, signing and linked addenda, audit, submission and reopen/reset, and PDF chart export. Blank fields remain unrecorded, not normal. Instructor-only case notes stay outside student views and exports.

The initial build is not the final classroom release. Test the teacher-mediated handoff, all clinical terminology, Chromebook usability, PostgreSQL container operation, multi-user load, and backup/restore. Repeatable clinical rows, protected image attachments, richer prior-provider histories and classroom-ready retention/oversight workflows remain follow-up work; no MAR, SBAR, auto-grading, live clinical hints or generated diagnoses are added.

## 11. Roadmap and scope boundaries

Build in increments, preserving student workflow and source-field coverage. The following order is a proposed implementation plan, not a promised delivery schedule.

1. **Clinical UX prototype:** Original patient directory and chart layout; intake/history, HPI, ROS, physical examination, vitals and SOAP. Review terminology and field mapping with the teacher before expanding.
2. **Persistent sandbox:** PostgreSQL-backed patient templates, independent student workspace/chart copies, teacher dashboard, CSV import, case publishing, class scoping and teacher-mediated student access.
3. **Professional record behavior:** Draft autosave, electronic signing, immutable signed entries, linked addenda/corrections, historical chart entries, pause/reset/reopen, audit and retention controls.
4. **Complete clinical chart and PDF:** Add the remaining essential modules (allergies/medication reconciliation, pain, ADLs, fall risk, skin/wounds, results/imaging, care plans, simulated orders, education and discharge as not already implemented), and complete the portfolio export. Validate against the three instructor artifacts.
5. **Classroom readiness:** Test permissions, network/TLS, Chromebook usability and accessibility, concurrent editing and export, backup/restore and real teacher workflows using fictional cases. Pilot for the approximate two-period unit and revise.

Explicitly deferred or excluded: MAR; intake/output; SBAR; separate inpatient/ED/LTC applications; full-shift and multi-provider collaboration; dynamic case events; automatic grading; competency analytics; real clinical decision support; diagnoses or treatment generated for the learner; billing, scheduling, external records, real prescription delivery or production EHR integration; public access, OAuth and mobile-first design; direct Google Classroom API integration. Clinical safety alerts and optional post-submission terminology notes are decisions to validate, not reasons to delay the core sandbox.

## 12. Classroom acceptance criteria

Release to a graded classroom activity only after all essential clinical modules and applicable protections are functional and teacher-approved.

- A Health Sciences teacher can create, duplicate, preview and publish a patient with selected prefilled information, import a CSV roster, and manage a class without editing source code or a database.
- Two students can independently update an identical starting case; each sees only their own chart changes. A later master edit or newly published case does not overwrite an existing chart. Another teacher's classes are inaccessible without authorization.
- Students can document every required field in Appendix A and the other worksheet sections; they can clearly distinguish HPI, past history, ROS, physical exam and SOAP sections, with no inferred or prefilled normal findings unless deliberately set by the teacher.
- Students can sign records, correct them through linked addenda and retain original signed entries. The teacher can inspect authorship and changes, pause/reset and reopen work without unauthorized mutation of signed history.
- Students and teachers can export a complete, readable PDF at any stage, including incomplete entries, signed records and prior context. Instructor-only material is excluded. Manual upload to Google Classroom works.
- A representative Chromebook user can navigate and chart using keyboard/touchpad, with labeled controls, visible focus and legible content at ordinary zoom. Class-sized load and interrupted-session tests demonstrate reliable saves, correct status and safe exports.
- Class deletion has a deliberate confirmation flow and removes only that cohort's associated records; shared templates remain intact. Backup recovery and ordinary container rebuilds preserve expected persistent data, while archived/deleted records follow the declared retention policy.
- The instructor validates all clinical vocabulary and forms and can carry out a representative formative and summative activity within the intended two-period unit. No assessment workflow requires automated grading.

## 13. Decisions for instructor review before classroom release

The interview establishes the scope and philosophy. The following details are intentionally unresolved or proposed rather than treated as approved.

- **Student session identity:** Validate the provisional teacher-mediated browser handoff/resume in the homelab or choose a different low-friction approach that reliably prevents accessing another student's work.
- **Clinical field details:** Review the initial wireframe, all source questions, terminology, labels, units, pain scale and choices for unknown/not asked/not assessed; define specific ADL, fall risk, wound, lab, imaging, care-plan, orders, education and discharge fields.
- **Patient Builder activity:** The current worksheet lets students create a role-play patient and withhold its diagnosis; decide whether V1 needs a student-accessible private builder, or whether teacher-authored cases and a role-play sheet are sufficient.
- **Submission and feedback:** Confirm whether a submission snapshot/status is necessary when most work is manually exported, and whether a small teacher-curated terminology review belongs in V1 or later. Confirm who can see it and when.
- **Alert policy and naming:** Determine if any instructional/clinical alerts are desirable, clarify branding and approve the original chart interface. No alert should supply a student diagnosis or answer.
- **Operations:** Confirm school host/DNS/TLS, backup retirement policy and the expected concurrent classroom size with CAL IT. The proposed technical stack is closely aligned with dental, not yet benchmarked for this app.

Changes to this charter should be explicit. New clinical modules and significant scope changes require agreement between the instructional and technical owners. Update requirements and architecture records as the project moves into development; the original clinical workflow and enduring philosophy govern trade-offs.

## Appendix A — Complete structured interview coverage

This is the field-level checklist from the instructor's Patient Assessment / SOAP Notes worksheet (pages 2–5). It is an implementation and clinical-review reference, not additional grading criteria. Every body system also includes the worksheet's open-ended question for additional symptoms/comments. Corresponding objective examination sections must exist separately. Clinical labels can be refined with the instructor without dropping the meaning of a question.

- **HEENT:** Changes in vision; blurry vision; recent head injury; use of glasses or contacts; difficulty hearing; difficulty swallowing; additional symptoms/comments.
- **Neck:** Swelling or lumps; pain or stiffness; difficulty moving the neck; additional symptoms/comments.
- **Cardiovascular:** Chest pressure or pain; heart racing or skipping; shortness of breath with activity; leg swelling; lightheadedness when standing quickly; additional symptoms/comments.
- **Respiratory/lungs:** Cough; shortness of breath; wheezing or chest tightness; additional symptoms/comments.
- **Gastrointestinal:** Nausea/vomiting; abdominal or stomach pain; changes to bowel movements; constipation or diarrhea; recent weight loss or gain; additional symptoms/comments.
- **Genitourinary:** Pain or burning with urination; increased urinary frequency; blood in urine; waking at night to urinate; additional symptoms/comments.
- **Skin:** Rashes; itching/irritation; new or changing moles; sores/wounds; slow-to-heal sores/wounds; additional symptoms/comments.
- **Neurological:** Headaches, dizziness or fainting; numbness/tingling; memory or concentration problems; difficulty speaking or understanding others; additional symptoms/comments.
- **Musculoskeletal:** Joint pain/stiffness; muscle weakness/pain; recent injuries; difficulty walking or balancing; joint swelling; additional symptoms/comments.

## Appendix B — Source and decision basis

- Health Sciences requirements interview, December 30, 2026: audience, clinical setting, module priorities, documentation practices, sandbox-first pivot, formative/summative behavior, teacher tools, accessibility, deployment, export and retention.
- Instructor artifact: *Patient Assessment / SOAP Notes – Sheet1*, six pages. Used for patient history, full ROS, pain, physical exam and vital signs requirements.
- Instructor artifact: *05. Patient Builder (25_26)*, two pages. Used for role-play case design, hidden diagnosis, interview responses, examination findings and consistent demographic/history fields.
- Instructor artifact: *06. [SUMMATIVE] – SOAP Notes Write Up (SHIELDS 25_26)*, one page. Used for the independent SOAP write-up, two provisional diagnoses and plans addressing one symptom and both diagnoses.
- [CAL Dental Charting architecture](https://github.com/shields10-CAL/cal-dental-app/blob/main/ARCHITECTURE.md), [application dependencies](https://github.com/shields10-CAL/cal-dental-app/blob/main/app/requirements.txt), [Compose deployment](https://github.com/shields10-CAL/cal-dental-app/blob/main/app/compose.yaml), and [platform preview README](https://github.com/shields10-CAL/cal-dental-app/blob/main/app/README.md), reviewed December 30, 2026. These establish the technical precedent, not a claim that the dental application or the proposed EHR is ready for real clinical use.

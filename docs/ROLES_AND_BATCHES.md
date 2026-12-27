# Biqat | Roles, sign-in and teaching groups

See the [role rollout guide](ROLE_ROLLOUT.md) for changes to permissions, grading and sign-in.

**Menbere Tsehay Training Series · Staff handbook and rollout plan**

25 December 2026 · Based on Frappe Learning 2.60.1 and the Biqat custom app

**Use one personal sign-in per person.** Students can register themselves where sign-up is enabled. Staff can use that same sign-in process, but an authorized person must decide what they can do. An instructor who only supplies material or joins a live class can participate without a Biqat login.

**Today** describes the app after the workspace release is installed and migrated. Until then, the previous email-based grading rule is still in effect. See [Rollout and checks](#rollout-and-checks) before upgrading. The live site's email delivery, Google sign-in and local permission overrides need to be checked separately. **Proposed** describes changes to build and test before promising them to staff. The migration creates no staff appointments automatically.

## Quick decisions

| If someone says… | Start here |
|---|---|
| “Do I need a new Gmail address or another password?” | [Accounts and invitations](#accounts-and-invitations) |
| “I have an instructor. Which buttons should I use?” | [Onboard an instructor today](#onboard-an-instructor-today) |
| “I want to run a Saturday class for 20 lawyers.” | [Courses, programs and batches](#courses-programs-and-batches) |
| “Who sees the written answers?” | [Assessment and feedback](#assessment-and-feedback) |
| “What will I see when I sign in?” | [Home screens](#home-screens) |
| “Who confirms a bank transfer?” | [Finance and enrollment](#finance-and-enrollment) |
| “Can we switch everyone over now?” | [Rollout and checks](#rollout-and-checks) |

## Accounts and invitations

Think of a **login** as the person's identity, a **role** as their job, an **assignment** as the courses or groups they work with, and an **enrollment** as their place as a learner. Someone can teach mediation and study arbitration with the same login.

### Do we create an email for each employee?

No. Ask which individual address they will use. Prefer an institution-managed address for staff where available. A normal Gmail account or a work address connected to Google can use Google sign-in. A new university mailbox does not automatically have a Google account. Creating a Biqat user does not create a Google account or mailbox.

| Person | Needs a Biqat login? | What to do |
|---|---|---|
| Student | Yes to participate | Sign in with Google where enabled, then enroll in a course or batch. A login alone does not reserve a seat. |
| Guest speaker or content contributor | No for materials or a calendar invitation | Obtain consent for the public profile. Arrange the session with the coordinator. Public credit and invitations do not grant grading access. |
| Assisted instructor who grades | Yes | Use their normal login. Link the account to an enabled profile and a course through Biqat Teaching Assignment. No broad staff role is needed for the Biqat grading panel. |
| Independent instructor | Yes | Identify the courses they own. For trusted authors use Course Creator and the native course instructor list in Desk. Give separate grading assignments as needed. |
| Moderator | Yes | Use a named account. Administrator approves the appointment and grants the existing Moderator role only to a trusted coordinator. |
| Finance officer | Yes | In LMS Settings → Users, select Finance Officer. Desk displays it as Biqat Finance Officer. This provides payment review and reconciliation. Keep the institution’s cash register for manual receipts. |
| Administrator | Yes | Keep full oversight of the entire platform. Use named accounts for routine work and safeguard the built-in Administrator account for full control and recovery. Never share it. |

### Two ways to start

**A. The person already has a Biqat login or can register with Google.** This is the easiest route for most instructors.

1. Confirm their identity and approved email directly. Search for the existing user in Frappe Desk → **User** before creating another. Check for an existing instructor profile as well.
2. If no account exists and Google registration is enabled, have them open the current secure site → **Login → Google** and choose that exact address. A first Google sign-in can create the user. Frappe checks the email against existing users, and this LMS adds Student when creating users.
3. Confirm the email shown on the signed-in account. A different Google address can create a separate student record. Prefer the existing account so completed work stays together.
4. Assign the approved job or instructor link as described below. Ask the person to sign out and back in, then verify their own work appears and unrelated work stays private.

**B. The institution provisions the account first.** Use this when registration is closed, a staff account must be approved in advance or the person has no Google account.

1. An administrator opens Frappe Desk → **User → New**, enters the approved email and name, checks that the account is enabled, and saves. Use the least access needed. An ordinary learner or assisted grader does not need broad Desk access.
2. Where Google login is configured, the person can use the matching Google identity for the existing account. They do not need to register again.
3. Otherwise, if password login is enabled, use the welcome or password-reset flow after confirming outbound email works. The person sets their own password. Never request their Google password or send a shared staff password.
4. If registration or mail fails, the administrator checks user status, provider settings and mail delivery. Do not create a second account or grant Administrator to get around a login issue.

**Example invitation**

> Please sign in to Biqat with the email we confirmed together. Choose Google if that address is connected to Google. You may see the student page on your first visit. Once we confirm your account, we will connect your teaching assignment. Please let us know whether you see Grading and the expected course. We do not need your password.

### Manage roles in LMS Settings

1. As Administrator or System Manager on desktop, choose **Home → Administration → Manage users** or **Settings → Users**. Search by email before adding anyone.
2. For an existing member choose **⋯ → Edit member**. For a new member choose **New** and enter the approved email and name. The LMS automatically adds Student to new accounts. A staff member can also learn using the same account.
3. Choose the approved switches and select **Save** or **Add**. Staff changes require administrative authority. A moderator can manage Student access but cannot promote a user to staff. For accounts controlled by a Frappe Role Profile, use Desk to update that profile.
4. Verify the role badge or use the role filter, then ask the person to sign out and back in. You can also review a person's roles from the Roles tab on their LMS profile. Desk and LMS use the same account. A second registration is unnecessary.

| LMS switch | Frappe role in Desk | Default Home when this is the only staff role |
|---|---|---|
| Student | LMS Student | Learning |
| Course Creator | Course Creator | Teaching |
| Evaluator | Batch Evaluator | Teaching |
| Moderator | Moderator | Academic |
| Finance Officer | Biqat Finance Officer | Finance |

**Teaching assignments** grant marking access to a particular course or group. They stay separate from the five switches. The built-in Administrator account and System Manager privileges remain outside the LMS role picker.

## Onboard an instructor today

**First decide which submissions the teacher is allowed to review.** Choose a named batch for a single intake. Leave the batch blank only for a reviewer responsible for the entire course. If a guest only contributes a talk, do not create a grading assignment.

| Teaching arrangement | Instructor does | Biqat does |
|---|---|---|
| Contributor or guest | Supplies an approved lesson, records a talk or attends a session | Publishes, schedules and manages all marking. No platform account required. |
| Assisted grader | Opens Grading, reads answers, enters a decision and feedback | Prepares, uploads, enrolls, schedules and handles support. |
| Independent author | Creates lessons and assessments, reviews work and manages assigned classes | Reviews publication, provides support and covers absences. |

### Three independent decisions

1. **Who receives credit?** Open Settings → Users → Instructor profiles → Manage instructors. Add or edit the profile. In Courses → course → Settings → Instructor, choose the public teacher. Add their batch attribution separately. Contact Email is for correspondence and live-class invitations. Neither email nor attribution grants access to student work.
2. **Who marks work?** Administrator or Moderator opens Home → Academic → Teaching assignments → New. Choose the named Teaching account, enabled Public instructor profile, Course and optionally Batch. Check Enabled and save. A blank Batch authorizes all groups, ungrouped work and historical submissions for that course. To revoke access, disable the assignment. To move a teacher to another group, disable the old assignment first.
3. **Who can edit?** For a trusted independent author, grant Course Creator and add their user to the internal Instructors table on the relevant LMS Course in Desk. The public picker is separate. Do not assign an author role for marking alone. Native authoring also carries wider LMS capabilities, including course progress tools. Keep batch-only markers on the assisted path.

### First-day checklist for an assisted grader

1. Have the instructor sign in once using the confirmed personal email, or create the user first. Existing students keep their original account and enrollments.
2. Confirm the profile, then create the explicit assignment above. Agree on a feedback deadline and who covers absences. One teaching account uses one public profile across its active assignments.
3. Sign out and back in. Open Home → Teaching → Grading → Pending. Find a fictional example for the right course, verify unrelated work is absent and confirm that the learner sees the returned comment in Learning → My feedback.
4. Optional submission alerts go to the assigned account email. The opt-in setting belongs to the profile. Test email delivery. For a teacher working offline, the coordinator can enter the approved decision and credit the appropriate instructor. Do not share passwords.

**Publication.** A course editor opens Home → Teaching → Submit for review on a draft. The academic coordinator opens Academic → Course reviews → Review course and chooses Return to author or Publish. This governs course publication, not version approval for every edit to a lesson already online. The original Publish button can still appear to an author, but the server restricts publication changes to academic staff and administrators.

## Courses, programs and batches

A **course** is what you teach. A **program** is a path through several courses. A **batch** is a particular group of people learning together. A **live class** is one meeting of that group. You can offer a course without creating any batches.

| | Ordinary course enrollment | Program | Batch |
|---|---|---|---|
| Main question | What will I learn? | Which courses belong together? | Who is studying together, and when? |
| Example | Mediation Negotiation | Dispute Resolution, with mediation and arbitration | March Saturday Group, 20 lawyers |
| Typical learner experience | Work through chapters, lessons, quizzes and assignments | Follow a selected set of courses | Join a named group, attend classes and see group announcements |
| When useful | Individuals can start at different times | Faculty want a coherent curriculum | A firm, faculty or intake needs a shared timetable, seats and group follow-up |
| What it does not imply | A seat in a live teaching group | A scheduled class or allocated seat | A new copy of lessons, a separate gradebook or a new staff role |

A batch is a standard Frappe Learning feature. Biqat adds public instructor attribution, invitations for managed teachers with an email, and scheduling that uses the batch time zone. The underlying manager is still a Frappe user. Selecting an expert for display does not make that expert the batch administrator or meeting host.

### Example • the same course, two intakes

Suppose Biqat offers **Mediation Negotiation**. Hana enrolls directly and studies at her own pace. A law firm sends 20 lawyers for four Saturdays in March. Another 15 attend in June.

- Keep **one course** if both groups use the same materials. Create **two batches**, one for each intake. Each can have its own dates, seats, announcements and meetings. Hana has no reserved seat in either group.
- At batch enrollment, this version checks the linked courses and creates any missing course enrollments. If Hana later joins March, her existing enrollment is reused. Joining a second batch does not reset her course progress or give her a fresh attempt.
- A change to the shared course can affect both groups. If a later intake needs a frozen version, separate assessment attempts or materially different content, plan a separate course version and check its access.
- **Grading boundary.** The server records a batch at submission when the learner has exactly one membership linked to that course. This is an inference from the roster, not proof of the learner's intent. Multiple matching memberships, none or legacy submissions leave the group blank. Batch-only reviewers cannot open those items. An academic coordinator or course-wide reviewer handles them. A learner enrolled independently as well as in one batch will be associated with that batch. Check the roster before collecting assessed work.

### Run a batch today

1. **Plan.** Name a coordinator and teacher, list the courses, agree on dates, capacity, eligibility and fees. For a one-off meeting, decide whether you need a group roster and follow-up at all.
2. **Create.** As an authorized coordinator, choose **Batches → New Batch**. Use a clear title such as “Mediation | March | Saturday group”. Set the start and end dates, times, time zone (Addis Ababa for local sessions), medium, seats and description.
3. **Prepare.** In the batch's **Settings**, add the courses before inviting students. Choose the public teachers. Check **Enrollment & Certification → Allow Self Enrollment** for a free open group. Leave it off for an invitation-only group. Agree on the manual admission process before offering a paid group.
4. **Admit.** Publish when ready. For a free open group, the registered learner opens the batch and chooses **Enroll**. For a closed group, the coordinator can create an **LMS Batch Enrollment** in Desk using the correct batch and member with the necessary permissions. Verify the named learner, available seats and payment approval before adding them.
5. **Check.** Open the batch **Dashboard → Students** and verify the roster and linked course access with a test learner. Check later course additions individually. Do not assume that changing a batch or removing someone reverses existing course enrollments.
6. **Teach.** Use **Classes** for sessions, **Announcements** for group updates and **Discussions** for questions. Confirm the invitation, date and joining link with a test participant. A meeting invitation by itself does not enroll the teacher or participant.
7. **Close.** Review outstanding work and completion requirements before issuing certificates. Preserve records for review. For the next intake create another batch and reuse the course where appropriate.

## Assessment and feedback

| Learner action | What happens today | Who follows up |
|---|---|---|
| Answers a multiple-choice or fixed-answer question | The LMS compares answers against the configured key. | Teacher checks the key and investigates disputed items. |
| Writes an open-ended quiz answer | Each written answer appears for human marking. A mixed quiz can have some automatic marks while written answers are outstanding. | Assigned grader enters marks within the maximum, adds feedback and chooses **Save marks**. |
| Submits an assignment or a file | The submission waits in **Grading → Pending** with its question, response or file. | Reviewer reads the work, enters feedback, selects Pass, Fail or Not Applicable and chooses **Save grade**. |

The grading panel brings pending assignments and open-ended answers together, oldest first. Use **Type**, **Course**, **Status**, search and, where available, **Instructor**. A filter helps find records. It does not restrict authorization.

**Example.** A learner earns 6 out of 6 on automatic items. A teacher gives a written explanation 3 out of 4 with the comment “Identify which term still requires agreement.” The intended final total is 9 out of 10. Biqat recalculates the quiz total when marks are saved and sends the learner a notification when all open answers are marked. Assignment decisions also generate a learner notification. Instructor submission emails are optional, depend on mail delivery and are separate from learner notifications.

**Who is responsible?** Before publishing, name one primary reviewer, a backup and a feedback deadline. The queue can be visible to multiple people. It does not promise that one teacher has accepted responsibility. If no linked instructor is available, an authorized academic coordinator should check Pending. For a correction, locate the item under **Graded**, confirm the reason and record it before changing the mark. Biqat records who entered the current grade and the credited instructor. It does not provide a complete history of all previous decisions.

**Learner feedback.** Learning → My feedback shows the latest 50 assignments and open answers together, with pending work labeled Awaiting review. A regrade to zero updates the percentage. Follow up before issuing certificates because the native LMS can show automatic points before manual grading finishes. The feedback list is not a certification gate.

## Home screens

Open **Home** at the configured LMS path (normally `/lms`). Ordinary password and Google sign-ins default to LMS Home. A direct course or lesson link can still return to that material. Guests see the public series page at the root. Signed-in visitors to the series page return to LMS Home. The buttons at the top of Home switch views without changing accounts.

| Workspace | Who sees it | Main actions |
|---|---|---|
| Administration | Administrator and System Manager | All workspaces, user management, teaching assignments, instructor profiles, site settings and statistics. |
| Academic | Moderator and administrators | Review drafts, publish or return them, oversee all grading, manage teachers and batches. |
| Teaching | Assigned graders, native course editors, Course Creators, Batch Evaluators and administrators | Assigned courses, classes for linked groups, review queue when authorized, draft submission for editors. |
| Finance | Biqat Finance Officer and administrators | View received or pending LMS payments, spot missing enrollments and mark independently checked payments reconciled. |
| Learning | Signed-in users | Personal progress, courses, certificates and feedback. |

**More than one job.** Each fresh login starts at the first available workspace in the table, from Administration down to Learning. A manual choice is remembered in the current tab during that login. For example, someone with both Moderator and Finance Officer starts in Academic and can choose Finance. Home rechecks permissions and falls back to the first allowed view if access changes. An instructor can choose Learning to study and Teaching to mark. The Grading panel excludes their own submissions. Finance officers cannot reconcile their own payments.

Finance hides course and assessment links while reviewing payments. Switch to Learning to see course navigation again. Changing views leaves the account’s permissions intact. Native pages and any additional roles still apply. Administrator retains full platform access. Workspace switching does not impersonate another person.

## Finance and enrollment

**Keep Finance separate even when Chapa is connected.** An automated payment can settle an ordinary purchase. A person must still reconcile deposits, investigate duplicate charges, handle sponsored groups and resolve missing enrollments. Administrator retains oversight.

**Today.** An administrator enables **Finance Officer** in LMS Settings → Users, or **Biqat Finance Officer** in Desk → User → Roles. Existing Desk grants appear in LMS automatically. Sign in with that account and open Home → Finance. Filter by Received or Pending. Match the reference, learner, amount and currency against the actual settlement. Select **Mark reconciled** only after an independent check. This records the officer and time on a received payment, once. It does not collect cash, issue a refund, mark an unpaid item paid or create an enrollment. A missing enrollment is a prompt to investigate. Payments for certificates have no seat indicator.

Chapa is still a placeholder. Existing batch enrollment rules allow some privileged roles to bypass payment checks. A seat on a roster is not proof of payment. Give finance staff the dedicated role without Moderator or course roles.

**Interim process.** Finance confirms the bank or cash register entry and records the reference, learner, course or batch, amount, currency, date and verifier. The coordinator sees the approved learner list and adds the right participants. The two compare the approved list against the actual roster. Keep a signed exception for a scholarship or a fee waiver. Do not rely on a screenshot alone.

**Proposed finance workflow**

| Situation | Finance action | Enrollment outcome |
|---|---|---|
| Normal Chapa purchase | Server verifies payment status, reference, amount, currency and purchase. Finance reconciles the settlement. | Grant the purchased course or batch once. Repeated notifications must not add seats twice. |
| Cash or bank transfer | Match the receipt with the register or bank entry. Record who verified it. | Release the seat after approval and a capacity check. |
| Employer pays for 20 lawyers | Match one invoice to the approved roster and agreed seat count. | Coordinator adds those 20 learners to the named batch. Finance checks for missing or excess seats. |
| Paid but missing access | Locate the verified payment, check the intended account and escalate a full batch. | Repair the missing enrollment without charging again. |
| Refund, duplicate or waiver | Record the reason and obtain a second approval. | Apply the institution's access policy separately. Keep the academic record. |

## Rollout and checks

### Upgrade an existing Bench

1. Before replacing the previous release, back up the site with files and schedule a maintenance window. Keep an administrator available. Test the release on a copy first.
2. After fetching the new code and before migration, run `bench --site biqat.localhost execute biqat_lms.access.review_existing_access` in a private terminal. It lists former profile/email matches and Creator or Evaluator accounts. It changes nothing. Keep the output private and confirm the right course and batch with the academic coordinator.
3. Run `bench --site biqat.localhost migrate`, `bench build --app biqat_lms`, `bench --site biqat.localhost clear-cache` and `bench restart`. Migrate creates teaching assignments as a record type, the Finance role and the submission and payment fields. **Former email matches, Course Creators and Evaluators lose blanket grading access.** Administrator, System Manager and Moderator retain academic oversight.
4. Create each approved teaching assignment and finance appointment explicitly. Leave contributors without assignments. No historical group is inferred. Test the checks below before opening access.
5. For rollback, restore the previous app revision with its matching database and files backup during maintenance. Review any work recorded since the backup before restoring. The earlier release uses email-based grading.

### Still proposed

Separate refund and manual payment approvals, Chapa checkout and automatic enrollment, full grade history, reviewed completion gates and publication control over revisions to live lessons need further development. Keep the interim processes above until each is tested.

### Access checks before launch

Use fictional records and separate test accounts. Verify both the visible menus and whether a saved direct link can still open another person's record.

| Test | Expected result after migration |
|---|---|
| New student signs in twice with the same email | One user, learner Home, no staff tools. |
| Guest teacher is added to a class | Invitation only, no access to submissions. |
| Assisted instructor teaches March only | Can grade March work, cannot open June answers or publish lessons. |
| Independent instructor edits a draft | Can submit it for review. Moderator controls publication. |
| A learner becomes an instructor | Existing enrollment and progress remain. Both permitted workspaces are available. |
| A moderator reviews a paid intake | Can see admission status without bank details or authority to refund. |
| Existing Desk finance user opens LMS after signing in | Finance opens with payment filters. Learning remains available. |
| Administrator turns off Finance Officer in LMS | Desk reflects the removal. After signing in again, a student-only user sees Learning and cannot access finance records. |
| Finance officer opens a grading link | Access denied. An approved payment can still be matched to enrollment. |
| Administrator opens each area | Full institutional visibility and a record of sensitive changes. |
| Instructor assignment ends | Teaching access is removed. Existing grades and personal learning history remain. |

**When someone leaves or changes jobs.** Reassign pending reviews and upcoming sessions first. Remove obsolete staff roles, internal course and batch permissions, and active teaching assignments. Keep approved public credit where appropriate. Revoke active sessions when necessary. If the person continues as a student, test that their personal learning history is intact. If they leave completely, disable the account instead of deleting academic records.

### Appointment record to copy for each person

- Name and verified login email:
- Existing user located or provisioned:
- Public credit and approved contact use:
- Primary role and additional responsibilities:
- Courses, batches and dates covered:
- Can grade / edit / schedule / approve / verify payments:
- Approver, backup reviewer and next access review:
- First login checked, unrelated records denied and date tested:
- End date, handover owner and removal confirmed:

## Maintainer references

- [Managed instructor publishing instructions](MANAGED_INSTRUCTOR_WORKFLOW.md)
- [Grading access, course filtering, results and notifications](../biqat_lms/grading.py)
- [Instructor management and batch manager checks](../biqat_lms/api.py)
- [Access rules and pre-upgrade inventory](../biqat_lms/access.py)
- [LMS and Desk membership](../biqat_lms/members.py)
- [Login defaults](../biqat_lms/navigation.py)
- [Workspace actions and finance checks](../biqat_lms/workspaces.py)
- [Learner dashboard](../biqat_lms/home_dashboard.py)
- [Payment defaults](../biqat_lms/setup/payment_defaults.py)
- [Installation and workflow history](IMPLEMENTATION_HISTORY.md)
- In the pinned LMS app, see `lms/hooks.py`, `lms/lms/user.py`, `lms/lms/api.py` (save_role), `lms/lms/doctype/lms_batch_enrollment/lms_batch_enrollment.py` and `frontend/src/pages/ProfileRoles.vue`. Google account matching is in Frappe's `frappe/utils/oauth.py`.

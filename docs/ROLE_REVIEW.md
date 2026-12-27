# Biqat LMS role review

26 December 2026 · Initial role review complete

This is the original decision record. See the [rollout guide](ROLE_ROLLOUT.md) for the implementation and remaining checks.

## Implementation order

1. Align staff and student access across LMS Settings, Desk, navigation and server permissions. Keep the student homepage. Check existing accounts and verify password recovery before enforcing the sign-in change on the live site.
2. Fix instructor course creation, automatic grading responsibility, publication review and course-level student progress.
3. Build the dedicated Grading page, grouped quiz attempts, notifications and optional daily summary. Test each role against its allowed actions and direct links.

Keep the existing assignment outcomes until lecturers review INS-08. Keep live Chapa activation and the finance arrangements separate from the role rollout. The payment table proposal remains open.

## Design standard for all Biqat screens

**Agreed · Applies to every role and all future UI work**

Use Frappe UI throughout Biqat. Reuse its components and follow the existing Frappe LMS patterns for navigation, page headers, typography, spacing, icons, tabs, lists, forms and actions. Where a custom view is needed, build it from those components and use Frappe’s theme colors.

Keep dark mode as the default. Check readability in both themes, including placeholders, selected options, keyboard focus and errors. Verify layouts on desktop and mobile with English and Amharic text.

## Administrator access

**Agreed · Applies to every instructor feature**

Administrators can perform every instructor task across all courses using their own accounts. This includes creating courses, updating lessons, managing assessments, reviewing student progress, grading and giving feedback. They should never need to sign in as the instructor or assign themselves to the course first. Keep the responsible lecturer in place when an administrator helps. Record who actually performed each grading action.

Test each instructor feature with an administrator who has no teaching assignment for that course, including courses created by someone else. Check both what appears on screen and what the server permits.

## Finance Officer

### FIN-01 · Top navigation

**Agreed. Awaiting implementation.**

Finance officers currently see both **Finance** and **Learning** because Home offers Learning to every signed-in user.

A dedicated Finance Officer account should open directly in **Finance** and show no Learning tab or learner shortcuts. The Student role that LMS adds automatically should not bring those controls back. Keep Administrator access to all workspaces.

**How to verify**

- Sign in with a dedicated Finance account, including one with the automatic Student role. Only Finance should be available on Home.
- Reload Home and try a previously saved Learning selection. Both should return to Finance.
- Check that payment filters and reconciliation still work, students still see Learning and administrators still see all workspaces.

The account separation decision in INS-01 also applies to Finance. Combining multiple staff jobs is a separate question.

### FIN-02 · Understanding a payment

**Current finding**

The example payment for Arbitration in Ethiopia shows ETB 4,000 received, a recorded reconciliation and **No enrollment**. The dashboard found no matching course enrollment. It does not show why.

The payment row currently shows the record creation date and internal record ID. These can differ from the bank transaction date and reference. Reconciliation records a review and leaves enrollment unchanged.

#### Automatic enrollment for verified online payments

**Agreed on 26 December 2026. Awaiting implementation.**

Once Biqat [verifies the payment with Chapa](https://developer.chapa.co/integrations/verify-payments) and matches the successful transaction to the order, amount and currency, the LMS must immediately enroll the student in the purchased course. The student can start learning without waiting for Finance approval. Finance can reconcile the payment later.

Chapa is currently a placeholder in Biqat. This decision applies to the planned integration.

**How to verify**

- A successful, matching payment results in Received, Enrolled and Reconciliation pending. The student can open the course immediately.
- A repeated confirmation creates no duplicate enrollment. A pending, failed or mismatched payment grants no new access.
- Marking the payment reconciled leaves existing course access unchanged.

#### Still under review

- **Payment table** — Show separate columns for payment, reconciliation and enrollment beside the student, course, amount, method and reference. Flag received payments without a matching enrollment for investigation.

### FIN-03 · Finance responsibilities and payment methods

**Deferred for discussion with the firm · 26 December 2026**

Chapa is the current focus. Keep the existing Finance workspace available for review. The presence of a Finance Officer role does not assign responsibility to either party. The working relationship, control of the merchant account, receipt of funds, reconciliation, refunds and reporting remain open.

Do not assume a manual payment process or build one during this review. Revisit it only if the parties identify a need. The decision to enroll students automatically after verified online payment still stands.

The combined firm-facing draft is `Presentation/Biqat-Platform-Review.md`. The original finance-only note is `Presentation/Biqat-Finance-Review.md`.

## Instructor

### INS-01 · Separate staff and student accounts

**Agreed on 26 December 2026. Awaiting implementation after review.**

The instructor screenshot shows Teaching and Learning together. The LMS currently adds Student when it creates a user, Home always offers Learning, and Google sign-in looks up an existing user by email. Hiding the tab alone would leave the underlying account shared.

**Decision**

- An instructor uses a staff email for teaching. An instructor who wants to study signs in with Google using a different email. The rule applies even if the instructor already has a personal enrollment.
- An instructor with only teaching duties sees Teaching. A dedicated finance officer sees Finance. Keep the tools each job needs, including an instructor’s ability to open assigned material for teaching. Preserve Administrator oversight.
- Keep staff and student access separate in both LMS Settings and Desk. If an administrator tries to give a student account staff duties, direct them to use a separate staff email. Include reviewers who have a Teaching Assignment without a staff role. A public instructor biography alone does not grant staff access.

**Sign-in and enrollment checks**

1. Offer clearly labeled student and staff sign-in choices. A returning student can use the same Google account and keep their progress.
2. If someone uses student sign-in and Google confirms an email already assigned to staff, stop before opening a session or linking that identity. Offer **Choose another Google account** and **Staff sign-in**. Display this message after identity confirmation.

   > This email is already used for staff access. To study, choose a different Google account.

3. Staff sign-in with the staff email still works. A staff account cannot switch to Learning, enroll as a learner, pay for personal enrollment or submit coursework, including through saved links or direct requests. Preserve staff course management, preview and grading.
4. Before rollout, review existing staff accounts for personal enrollments, submissions, payments and certificates. Preserve existing records and agree on any transfers before making changes. An automatically added Student role alone is not evidence of personal study.

### INS-02 · Staff invitations and sign-in

**Preferred approach · Awaiting implementation after review**

Use email and password for staff and Google for students. An administrator creates a named staff account with an approved email address and assigns the required responsibilities. Staff cannot register themselves. A staff email can be hosted by Google, but the staff member uses a separate Biqat password.

**Proposed onboarding and recovery**

1. Send a welcome link so each staff member sets their own Biqat password. Include **Forgot password?** on the staff form.
2. Verify invitation and reset delivery on the live domain. Confirm existing staff who used Google can sign in with a password before disabling Google for staff. Preserve built-in Administrator recovery access.
3. Test both sign-in paths, including direct links. Google sign-in must never open a staff session. Entering student credentials in the staff form must never grant staff access.

### INS-03 · My courses

**Finding · 26 December 2026 · Grading decision recorded in INS-06**

The instructor screenshot shows **No assigned courses yet** and no **Grading** button. A Course Creator or Batch Evaluator can open Teaching before anyone links their account to a course. The **Courses** button opens the general catalogue. **My courses** lists courses linked to the account for grading or editing. A public instructor credit alone gives neither permission.

**How to assign a course today**

- **Grading** — From Home → Administration → Teaching assignments → New, select the staff account, enabled public instructor profile and course. Select a batch for one group, check Enabled and save. Leaving Batch blank grants access to all groups, ungrouped work and historical submissions for the course. On refresh, the instructor should see the course and a Grading count, even when zero.
- **Editing** — Grant Course Creator and link the staff account in Desk → LMS Course → Instructors. Course Creator includes broader authoring tools. Keep grading-only staff on the first path.

**Planned change**

When an administrator uploads material for a lecturer, select that lecturer’s staff account once on the course. An instructor creating their own course skips this step. Preserve existing group restrictions and avoid expanding access to historical submissions.

### INS-04 · Independent instructor home

**Agreed direction · Awaiting implementation after review**

An instructor who prepares their own courses should be able to create a draft or receive an existing course from an administrator. This section covers independent instructors. Keep grading-only access available for assisted instructors.

The current Teaching screen adds Courses and Batches shortcuts and leaves the general LMS sidebar visible. The instructor has to enter the catalogue to start a course. Replace this journey with two destinations for an instructor working solely as a teacher.

1. **My courses** opens on sign-in. Show courses the instructor created and those assigned to their staff account, once each. Place **New course** here for authorized authors, even when the list is empty. Keep lesson and assessment editing inside the relevant course, subject to editing permission.
2. **Grading** shows pending assignments and open-ended quiz answers for the instructor’s assigned courses and groups. Show a count and a clear empty state. Exclude automatically marked questions. Distinguish having no grading assignment from having finished all pending reviews.

Remove the Learning switch, catalogue shortcuts, general search, Programs, Batches, Certifications, Quizzes and Assignments from this view. Keep account, language and sign-out controls. Preserve administrator oversight. Check course lists, direct links and server permissions so a teacher cannot edit another instructor’s course or read unrelated submissions.

### INS-05 · New course fails to save

**Confirmed issue in the reported flow · Fix proposed**

The custom picker in `lms_customizations.js` hides the internal Instructors field. It calls `list_instructor_profiles`, which is restricted to Administrator, System Manager and Moderator. An instructor sees a permission error, and the native form submits an empty Instructors table. The local LMS validation fallback saves a separate row without filling the required table on the course being validated. Frappe reports “Data missing in table: Instructors”.

For an authorized instructor creating a draft, populate the required course instructor row on the server from the signed-in staff account before validation. Show the instructor’s own name automatically. Keep public credit and profile management separate. Do not require the author to select another person or grant them profile management rights. Preserve the existing academic publication review.

**Acceptance check** — An independent instructor with no courses can save a first draft and find it under My courses after refreshing. A second instructor cannot manage it. Assign a separate course for one batch and check that only authorized work appears in Grading. Confirm that a grading-only teacher has no New course action.

### INS-06 · Who grades a course

**Agreed on 26 December 2026. Awaiting implementation after review.**

- **An instructor creates the course.** The creator automatically takes responsibility for grading. They never have to select themselves or request grading access.
- **An administrator uploads the course for a lecturer.** The administrator selects the lecturer’s staff account once on the course. That lecturer automatically receives the grading work and can mark it without learning how to upload or edit lessons.

In both cases, the platform creates the grading assignment automatically. The course appears in **My courses**. Written assignments and open-ended quiz answers go straight to **Grading**. Neither person needs to complete a separate setup form. Administrators can help directly without changing the course author or lecturer.

**Acceptance check** — Test both creation paths with a written assignment and an open-ended quiz answer. Confirm the responsible lecturer can open, grade and return feedback on both from Grading. Verify that an administrator uploading on a lecturer’s behalf does not become the assigned grader by default.

### INS-07 · Dedicated Grading page

**Agreed · Awaiting implementation after review**

The current pop-up counts each open-ended quiz answer separately. Three written answers from one student in a single attempt appear as three rows with the same quiz title.

Open **Grading** as a dedicated Frappe UI page from the sidebar and teaching dashboard. Use the full page for reading long submissions, entering marks and giving feedback. Preserve each role’s existing access limits.

- Open **Pending** first, oldest submission first. Use **Graded** for completed reviews.
- Show one row per assignment submission or quiz attempt, with the student, course, submission and a **Review** action.
- Show how many written answers remain in each quiz attempt. Open them together with separate marks and feedback for each question. Keep automatically marked questions out of the review queue.
- Count each pending submission once on the page and in navigation. Keep a partially marked attempt in Pending until the last written answer is graded.

**Acceptance check** — A quiz attempt with three written answers appears once. After two answers are marked, the row shows one left and the pending count stays the same. Marking the last answer moves the attempt to Graded. A second attempt by the same student appears separately.

### INS-08 · Assignment results

**Working proposal · Awaiting discussion with the teaching team**

The current assignment form offers Pass, Fail and Not Applicable. Feedback is optional. For the proposed form, use three decisions without a numerical score.

- **Pass** — The work meets the requirements.
- **Needs revision** — The student can use the instructor’s feedback to revise and resubmit the work.
- **Fail** — The work falls short of the required standard.

Ask the teachers to confirm the three decisions, when to request revision instead of recording a fail, and whether feedback should be required for both outcomes. The revision and resubmission process still needs review. This proposal applies to assignments only. Written quiz questions retain individual marks.

### INS-09 · Marking written quiz answers

**Agreed** — Keep numerical marks for quizzes, including individual written answers. The three proposed assignment outcomes remain a separate discussion with lecturers.

The instructor sees the question, the learner’s answer, the maximum marks and an optional feedback box. Saving an answer updates the quiz total. The platform sends a results notification once no written answers remain ungraded.

The current form starts an ungraded answer at zero. An instructor can accidentally save zero and finish a review without choosing a mark.

**Proposal** — Leave ungraded marks blank. Require an explicit whole number from zero to the question’s maximum. Allow an instructor to save progress and return to unanswered grading fields. Keep the attempt pending until every written answer has a mark.

**Acceptance check** — With one answer marked 7/10 and another left blank, reopening the attempt preserves 7/10 and the blank. Entering 0/5 deliberately completes the review and triggers the result notification. Verify the learner can find the score and feedback from the notification.

### INS-10 · Open grading from each course

**Agreed · Awaiting implementation after review**

In **My courses**, show **Grading** with a pending count beside each course the instructor grades. Make the same action available inside the course. One click opens the dedicated Grading page with that course already selected and its title visible. Show **Pending** first, with an option to view **Graded** work. Keep the course selected when filtering by Assignments or Quizzes and when returning from a submission.

Keep the sidebar **Grading** shortcut for a combined view across the instructor’s courses. Both routes use the same submissions, grading permissions and batch limits.

**Acceptance check** — With three assignments and two quiz attempts pending in Arbitration and one assignment pending in Mediation, the course counts are 5 and 1. The sidebar shows 6. Completing one Arbitration review updates the counts to 4, 1 and 5. A quiz attempt with several written answers counts once.

### INS-11 · Submitting a course for publication

**Agreed · Awaiting implementation after review**

Every new course requires approval before its first publication, including courses uploaded by administrators on behalf of lecturers. Use the existing Moderator and Administrator roles for approval. Instructors cannot publish directly.

1. The author selects **Submit for review**. Show **Under review** in My courses. Hide the Publish action from instructors.
2. The reviewer opens the course and chooses **Approve and publish** or **Return to author**.
3. Returning a course takes one click. Skip the comment form. The reviewer discusses changes directly with the instructor. Show **Changes requested** in My courses and let the author edit and resubmit.

The existing review action returns the course to In Progress. Check that the instructor can distinguish a returned course from a new draft.

### INS-12 · Updating existing lessons

**Agreed · Awaiting implementation checks**

After first publication, instructors with editing access can update existing lessons in their courses. Saving makes the update available to students immediately without another approval. Administrators can do the same across all courses. Grading-only access remains separate. Check that saving an edit keeps the course published.

### INS-13 · Student progress and enrollment

**Agreed · Awaiting implementation after review**

Instructors can view their students’ lesson progress, assignment results and quiz scores under **Students** inside each course. Respect any group restrictions. Keep grading in **Grading**.

Only administrators can manually enroll or remove students. Hide the standard **Enroll** action and any removal controls for instructors. Enforce the same limits on the server. Once the payment gateway is connected, verified online payments should enroll students automatically without staff approval.

**Acceptance check** — An instructor can view an authorized student’s progress but cannot add or remove a student through the dashboard or a direct request. An administrator can do both without a teaching assignment.

### INS-14 · Instructor notifications

**Agreed · Awaiting implementation after review**

The current Biqat alerts can email instructors separately for each submission. The existing count treats each written quiz answer as a separate item.

- Send an in-app notification to the responsible instructor for each new assignment submission or quiz attempt requiring manual review. Link directly to the work. Skip quizzes graded entirely by the platform.
- Show a **Grading** badge with the outstanding count. Follow INS-10 so one quiz attempt counts once regardless of the number of written answers.
- Offer one optional daily email summarizing pending work by course, replacing individual submission emails. In-app notifications and the badge work independently of the email preference.

**Acceptance check** — Submit an assignment and a quiz with three written answers. The assigned instructor gets two in-app alerts and sees two pending items. An instructor outside the assigned course or group receives neither. Check that opting into email produces one daily summary and opting out leaves in-app alerts active.

## Moderator

### MOD-01 · Academic coordination

**Agreed · Awaiting implementation after review**

Moderators review new courses, approve and publish them or return them to the author. They can monitor student progress and outstanding grading across courses and help instructors when needed. Keep financial management and administrative settings outside this role. Manual enrollment changes remain with administrators.

**Finding** — Biqat already provides an Academic workspace and restricts payment access. The standard LMS user menu still offers Settings to moderators, and the standard LMS Settings permissions include write access. Check effective permissions on the deployed site before rollout.

**Acceptance check** — A moderator can complete a course review and see progress and grading across courses. Verify that the same account cannot change administrative settings, manage payments or change enrollments from either the interface or a direct request. Keep administrator access intact.

### MOD-02 · Course content editing

**Agreed · Awaiting implementation after review**

Only administrators and instructors with editing access to the course can change its content. Moderators can preview drafts, approve and publish them, or return them to the author. The Moderator role alone grants no editing rights, including after publication. A moderator who also teaches can edit only the courses where they have instructor editing access.

**Finding** — The standard LMS grants moderators write access to courses, chapters and lessons. Biqat’s current course permission check also exempts moderators from the instructor check. Keep the review actions separate from general editing permissions on the server and in the interface.

**Acceptance check** — A moderator can review and publish a draft but cannot change the course description, lessons, quiz questions or assignment instructions. Verify the same limits on published courses. Confirm that an assigned editor and an administrator can still update the material.

### MOD-03 · Grading oversight

**Agreed · Awaiting implementation after review**

Moderators can see pending and completed work by course and follow up with the responsible instructor. Only the assigned graders and administrators can enter or change marks, assignment outcomes and feedback. A moderator who also teaches can grade only within their teaching assignment.

**Finding** — Biqat currently treats moderators as graders across all courses. Separate monitoring from grading on screen and on the server. Check that an account with only the Moderator role cannot save or change grades, including by assigning itself as a grader.

### MOD-04 · Who selects the lecturer

**Agreed · Awaiting implementation after review**

Moderators can see who teaches the course. Only administrators can manually select the lecturer when uploading a course on their behalf. Follow INS-06. No separate assignment step or replacement workflow is planned.

Frappe LMS includes an Instructors field on the course. Biqat added the separate Teaching Assignment record for grading access in commit `72d3f2e`. Moderators currently have permission to create, change and delete these records. Restrict that access when implementing the agreed role changes.

## Student

### STU-01 · Keep Home and restrict staff pages

**Agreed · Awaiting implementation and verification after review**

Keep the current student homepage, including the welcome panel, personal learning progress, guide and course cards in their current order. Students can see their own results, feedback and certificates.

Hide platform-wide **Statistics** and staff tools from student navigation and search. Block access through saved links and direct data requests as well. This includes course administration, staff grading queues, academic reviews, finance management and system settings. Preserve student access to their own course activities and checkout.

**Finding** — Biqat already filters the Statistics sidebar entry and restricts the chart endpoints. The standard LMS router still registers the Statistics page without a role check. Existing tests cover Guest access. Verify a signed-in student separately.

**Acceptance check** — Use a student account to check the menu, search and a saved link to `/lms/statistics`. Confirm that staff screens and data stay inaccessible, including after switching from an administrator account in the same browser. Verify that personal progress and feedback remain available.

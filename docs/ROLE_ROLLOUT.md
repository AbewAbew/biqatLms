# Biqat role rollout

This guide supersedes the earlier access and grading instructions in the staff handbook. The [review](ROLE_REVIEW.md) records the original decisions and proposed checks.

## Daily work

| Account | Where to start | What to do |
| --- | --- | --- |
| Student | Learning | Continue courses, complete work and view personal feedback. Staff Statistics and Grading links are restricted. |
| Course Creator | Teaching → My courses | Choose New course, save the draft, build lessons and submit for review. The creator automatically receives grading responsibility. |
| Assisted lecturer | Teaching → My courses | Open Grading beside the relevant course. Use Batch Evaluator for a lecturer who only needs to mark work. |
| Moderator | Academic | Open a submitted course, then approve and publish or return it from Academic. Check outstanding grading by course. Review alone gives no authority to mark work. |
| Finance Officer | Finance | Check received payments against records. Reconciliation records a check and does not grant course access. |
| Administrator | Administration | Manage accounts, help with any course from Teaching, grade submissions, review publication and oversee finance. |

Use Settings → Users → New for a new staff email. Select the staff role before saving. Use a different Google account for study. An instructor profile is public credit and cannot be used to log in.

When an administrator uploads a new course, choose the lecturer in **Teaching account** before saving. A Course Creator can edit and grade. A Batch Evaluator selected alone can grade while the administrator keeps editing responsibility. New courses create a grading assignment automatically. For an existing course, an administrator opens **Settings → Instructor for grading**, chooses the lecturer by staff email and clicks **Save grading access**. Use the LMS **Evaluator** role (Batch Evaluator in Desk) for lecturers who only grade. The course appears in **Teaching → My courses** on refresh, even with zero pending items. This gives access to past and future submissions for every group. It leaves editing access and the public course biography unchanged. Selecting a public profile in a previous version did not grant grading access. Select the staff account once after upgrading.

Remove an account in the same control and save to revoke its course-wide grading grant. A course editor may still see the course. To restrict grading to a particular batch, open **Biqat Teaching Assignment** in Frappe Desk instead. The course-wide selector leaves batch grants alone.

A returned draft shows **Changes requested**. Edit and submit again. Published lesson updates take effect when saved. Use **Grading** beside a course to see just its work. One quiz attempt counts once. Mark every written answer, including explicit zeroes, to finish. Assignment decisions retain the existing options pending lecturer review. Daily summary email is optional.

## Production checks

Follow the README backup, pull, migrate, build, cache and restart steps. Keep an Administrator session open. Check accounts privately on the VM with the following command.

```bash
bench --site biqat.localhost execute biqat_lms.accounts.review_accounts
```

Investigate staff accounts with learning history or a linked Google identity. Existing learning records are preserved. Verify outgoing mail, a real invitation, a staff password reset and sign-in, and a separate student's Google sign-in in private windows. Confirm that Google redirects to the current HTTPS host. Keep the default login policy while resolving any issues.

Once those checks pass, enable separate sign-in.

```bash
bench --site biqat.localhost set-config biqat_separate_login 1
bench --site biqat.localhost clear-cache
bench restart
```

Repeat both logins and try a staff email in the Google flow. Expect a prompt to use a different account. To restore the previous login policy set the same key to 0, clear cache and restart. Role restrictions still apply.

Test a draft, return, resubmission and publication with separate accounts. Verify a grading-only lecturer cannot edit lessons. Check a student's direct link to /lms/statistics, Finance-only navigation and both themes. Verify notifications and the daily mail scheduler using test submissions.

Chapa activation, verified payment enrollment and financial operating arrangements remain separate work. Do not use reconciliation as payment approval.

## Finance payments

Open Finance to see the recorded payments. Search by student, email, payment ID or order reference. Filter by course, payment status and the date the payment record was created. The end date is inclusive. The four figures cover all matching pages, with received amounts separated by currency.

- **Pending payments** counts payment records awaiting confirmation.
- **Unreconciled** counts received payments that Finance has yet to check.
- **Enrollment issues** counts received course or batch payments where the student has no matching enrollment. Certificate purchases are excluded. Investigate these rows with an administrator.

Open a row to see its references, source and reconciliation details. The LMS stores one reconciliation check with the reviewer and time. A missing payment method appears as **Not recorded**. After matching a received payment to the settlement record, tick the confirmation and choose **Mark reconciled**. This does not enroll the student or alter the payment status. You cannot reconcile your own payment.

## Moderator dashboard

Academic shows courses awaiting approval, published courses, pending grading and active batches. A batch is active when it is published and today falls between its start and end dates, including both dates.

Each review shows the course instructor names and latest submission date. The date changes on resubmission and stays the same during ordinary edits. Reviews already pending before this update show **Submission date unavailable**. They can still be approved or returned.

Open **View course** to review the material. Return to Academic to choose **Approve and publish** or **Return to instructor**. Publishing requires confirmation. Returning a draft immediately marks it as Changes requested.

**Grading oversight** lists the oldest work first. A written quiz attempt counts once while any written answer remains unmarked. Each row groups a course and its submission batch, where available. Follow up with the instructors listed or ask an administrator to assign a grader for unassigned work. The Moderator role alone gives no permission to grade.

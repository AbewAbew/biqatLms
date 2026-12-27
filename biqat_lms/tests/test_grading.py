from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from biqat_lms.grading import (
	daily_summary,
	get_grading_context,
	get_grading_filters,
	get_pending_count,
	grade_assignment_submission,
	grade_quiz_answer,
	list_gradings,
	notify_instructor_of_assignment,
	set_my_notification_preference,
)
from biqat_lms.home_dashboard import get_home_dashboard
from biqat_lms.workspaces import my_feedback, payments, review_course


class TestBiqatGrading(FrappeTestCase):
	def setUp(self):
		super().setUp()
		frappe.set_user("Administrator")
		test_id = frappe.generate_hash(length=8)
		self.instructor_email = f"grading-instructor-{test_id}@example.com"
		self.outsider_email = f"grading-outsider-{test_id}@example.com"
		self.student_email = f"grading-student-{test_id}@example.com"

		self.course = frappe.get_doc(
			{
				"doctype": "LMS Course",
				"title": f"Grading Course {test_id}",
				"description": "Course used to verify managed instructor grading.",
				"short_introduction": "Grading test course.",
				"published": 1,
				"instructors": [{"instructor": "Administrator"}],
			}
		).insert(ignore_permissions=True)

		self.other_course = frappe.get_doc(
			{
				"doctype": "LMS Course",
				"title": f"Unassigned Course {test_id}",
				"description": "A course this instructor is not attributed to.",
				"short_introduction": "Out of scope course.",
				"published": 1,
				"instructors": [{"instructor": "Administrator"}],
			}
		).insert(ignore_permissions=True)

		self.profile = frappe.get_doc(
			{
				"doctype": "Biqat Instructor Profile",
				"full_name": "Dr. Grading Expert",
				"contact_email": self.instructor_email,
				"enabled": 1,
				"courses": [{"course": self.course.name, "role": "Instructor", "display_order": 1}],
			}
		).insert(ignore_permissions=True)

		# These cases need several users each; Frappe throttles User creation to
		# 60/hour, which a full run of this suite would otherwise exceed.
		frappe.flags.in_import = True
		try:
			for email, first_name in (
				(self.instructor_email, "Grading"),
				(self.outsider_email, "Outsider"),
				(self.student_email, "Student"),
			):
				frappe.get_doc(
					{
						"doctype": "User",
						"email": email,
						"first_name": first_name,
						"enabled": 1,
						"user_type": "Website User",
						"send_welcome_email": 0,
					}
				).insert(ignore_permissions=True)
		finally:
			frappe.flags.in_import = False

		self.grant = frappe.get_doc(
			{
				"doctype": "Biqat Teaching Assignment",
				"teacher": self.instructor_email,
				"profile": self.profile.name,
				"course": self.course.name,
				"enabled": 1,
			}
		).insert()

	def tearDown(self):
		frappe.set_user("Administrator")
		super().tearDown()

	def _create_assignment_submission(self, course=None):
		course = course or self.course.name
		assignment = frappe.get_doc(
			{
				"doctype": "LMS Assignment",
				"title": f"Assignment {frappe.generate_hash(length=6)}",
				"type": "Text",
				"question": "<p>Explain the doctrine.</p>",
				"course": course,
			}
		).insert(ignore_permissions=True)

		return frappe.get_doc(
			{
				"doctype": "LMS Assignment Submission",
				"assignment": assignment.name,
				"assignment_title": assignment.title,
				"course": course,
				"member": self.student_email,
				"type": "Text",
				"answer": "<p>The learner's answer.</p>",
				"status": "Not Graded",
			}
		).insert(ignore_permissions=True)

	def _create_open_ended_quiz_submission(self, course=None):
		course = course or self.course.name
		question = frappe.get_doc(
			{
				"doctype": "LMS Question",
				"question": "Discuss the enforceability of the clause.",
				"type": "Open Ended",
			}
		).insert(ignore_permissions=True)

		quiz = frappe.get_doc(
			{
				"doctype": "LMS Quiz",
				"title": f"Quiz {frappe.generate_hash(length=6)}",
				"course": course,
				"max_attempts": 1,
				"total_marks": 10,
				"passing_percentage": 50,
				"questions": [{"question": question.name, "marks": 10, "type": "Open Ended"}],
			}
		).insert(ignore_permissions=True)

		submission = frappe.get_doc(
			{
				"doctype": "LMS Quiz Submission",
				"quiz": quiz.name,
				"quiz_title": quiz.title,
				"course": course,
				"member": self.student_email,
				"score_out_of": 10,
				"percentage": 0,
				"passing_percentage": 50,
				"result": [
					{
						"question": question.question,
						"question_name": question.name,
						"answer": "The learner's essay answer.",
						"is_correct": 0,
						"marks": 0,
						"marks_out_of": 10,
					}
				],
			}
		).insert(ignore_permissions=True)
		return submission

	# -- caller resolution ------------------------------------------------

	def test_instructor_is_recognised_by_assignment(self):
		frappe.set_user(self.instructor_email)
		context = get_grading_context()

		self.assertEqual(context["kind"], "instructor")
		self.assertEqual(context["profile"], self.profile.name)
		self.assertFalse(context["can_attribute"])

	def test_staff_are_unscoped_and_may_attribute(self):
		frappe.set_user("Administrator")
		context = get_grading_context()

		self.assertEqual(context["kind"], "staff")
		self.assertTrue(context["can_attribute"])
		self.assertIn(self.profile.name, [row["name"] for row in context["instructors"]])

	def test_unrelated_user_cannot_reach_the_grading_queue(self):
		frappe.set_user(self.outsider_email)
		with self.assertRaises(frappe.PermissionError):
			list_gradings()

	def test_disabled_profile_loses_grading_access(self):
		self.profile.enabled = 0
		self.profile.save(ignore_permissions=True)

		frappe.set_user(self.instructor_email)
		with self.assertRaises(frappe.PermissionError):
			list_gradings()

	# -- queue scoping ----------------------------------------------------

	def test_instructor_queue_is_limited_to_attributed_courses(self):
		mine = self._create_assignment_submission()
		theirs = self._create_assignment_submission(course=self.other_course.name)

		frappe.set_user(self.instructor_email)
		pending = list_gradings()

		ids = [row["id"] for row in pending["rows"]]
		self.assertIn(mine.name, ids)
		self.assertNotIn(theirs.name, ids)

		# The collapsed queue row identifies the course without opening it.
		row = next(row for row in pending["rows"] if row["id"] == mine.name)
		self.assertEqual(row["course_title"], self.course.title)

	def test_open_ended_answers_appear_in_the_queue(self):
		self._create_open_ended_quiz_submission()

		frappe.set_user(self.instructor_email)
		rows = [row for row in list_gradings()["rows"] if row["kind"] == "quiz"]

		self.assertEqual(len(rows), 1)
		self.assertEqual(rows[0]["course_title"], self.course.title)

	def test_staff_can_filter_the_queue_by_course(self):
		mine = self._create_assignment_submission()
		theirs = self._create_assignment_submission(course=self.other_course.name)

		frappe.set_user("Administrator")
		unfiltered = [row["id"] for row in list_gradings()["rows"]]
		self.assertIn(mine.name, unfiltered)
		self.assertIn(theirs.name, unfiltered)

		filtered = list_gradings(course=self.other_course.name)
		self.assertEqual([row["id"] for row in filtered["rows"]], [theirs.name])

	def test_staff_can_filter_the_queue_by_instructor(self):
		mine = self._create_assignment_submission()
		theirs = self._create_assignment_submission(course=self.other_course.name)

		frappe.set_user("Administrator")
		filtered = list_gradings(instructor=self.profile.name)

		ids = [row["id"] for row in filtered["rows"]]
		self.assertIn(mine.name, ids)
		self.assertNotIn(theirs.name, ids)

	def test_search_matches_the_learner(self):
		submission = self._create_assignment_submission()

		frappe.set_user("Administrator")
		self.assertIn(submission.name, [row["id"] for row in list_gradings(search="Student")["rows"]])
		self.assertEqual(list_gradings(search="nobody-by-this-name")["rows"], [])

	def test_queue_pages_oldest_first(self):
		first = self._create_assignment_submission()
		second = self._create_assignment_submission()

		frappe.set_user("Administrator")
		page = list_gradings(course=self.course.name, page_length=1)

		self.assertEqual([row["id"] for row in page["rows"]], [first.name])
		self.assertEqual(page["total"], 2)
		self.assertTrue(page["has_more"])

		page_two = list_gradings(course=self.course.name, page_length=1, start=1)
		self.assertEqual([row["id"] for row in page_two["rows"]], [second.name])
		self.assertFalse(page_two["has_more"])

	def test_graded_work_stays_reachable_for_correction(self):
		submission = self._create_assignment_submission()
		frappe.set_user("Administrator")
		grade_assignment_submission(submission.name, "Fail", "Missed the point.")

		self.assertNotIn(submission.name, [row["id"] for row in list_gradings(status="pending")["rows"]])

		graded = list_gradings(status="graded")["rows"]
		row = next(row for row in graded if row["id"] == submission.name)
		self.assertEqual(row["status"], "Fail")
		self.assertEqual(row["attributed_instructor_name"], self.profile.full_name)

		# A grader can revise their own call.
		grade_assignment_submission(submission.name, "Pass", "Revised after review.")
		self.assertEqual(frappe.db.get_value("LMS Assignment Submission", submission.name, "status"), "Pass")

	def test_pending_count_tracks_the_queue(self):
		frappe.set_user("Administrator")
		before = get_pending_count()["count"]

		submission = self._create_assignment_submission()
		self.assertEqual(get_pending_count()["count"], before + 1)

		grade_assignment_submission(submission.name, "Pass")
		self.assertEqual(get_pending_count()["count"], before)

	def test_filter_options_respect_the_graders_scope(self):
		frappe.set_user(self.instructor_email)
		options = get_grading_filters()

		course_names = [row["name"] for row in options["courses"]]
		self.assertIn(self.course.name, course_names)
		self.assertNotIn(self.other_course.name, course_names)
		self.assertEqual(options["instructors"], [])

		frappe.set_user("Administrator")
		staff_options = get_grading_filters()
		self.assertIn(self.other_course.name, [row["name"] for row in staff_options["courses"]])
		self.assertIn(self.profile.name, [row["name"] for row in staff_options["instructors"]])

	# -- assignment grading ----------------------------------------------

	def test_instructor_grade_survives_the_stock_permission_check(self):
		"""enforce_grading_permission reverts grading fields for unprivileged
		callers, so a managed instructor's grade must not be written via save()."""
		submission = self._create_assignment_submission()

		frappe.set_user(self.instructor_email)
		grade_assignment_submission(submission.name, "Pass", "Well argued.")

		stored = frappe.db.get_value(
			"LMS Assignment Submission",
			submission.name,
			["status", "comments", "biqat_attributed_instructor", "biqat_graded_by"],
			as_dict=True,
		)
		self.assertEqual(stored.status, "Pass")
		self.assertEqual(stored.comments, "Well argued.")
		self.assertEqual(stored.biqat_attributed_instructor, self.profile.name)
		self.assertEqual(stored.biqat_graded_by, self.instructor_email)

	def test_instructor_cannot_grade_a_course_they_do_not_teach(self):
		submission = self._create_assignment_submission(course=self.other_course.name)

		frappe.set_user(self.instructor_email)
		with self.assertRaises(frappe.PermissionError):
			grade_assignment_submission(submission.name, "Pass")

		self.assertEqual(
			frappe.db.get_value("LMS Assignment Submission", submission.name, "status"),
			"Not Graded",
		)

	def test_staff_grade_defaults_to_the_courses_managed_instructor(self):
		submission = self._create_assignment_submission()

		frappe.set_user("Administrator")
		grade_assignment_submission(submission.name, "Pass", "Recorded for the expert.")

		stored = frappe.db.get_value(
			"LMS Assignment Submission",
			submission.name,
			["biqat_attributed_instructor", "biqat_graded_by"],
			as_dict=True,
		)
		self.assertEqual(stored.biqat_attributed_instructor, self.profile.name)
		self.assertEqual(stored.biqat_graded_by, "Administrator")

	def test_learner_notification_credits_the_instructor_not_the_internal_account(self):
		submission = self._create_assignment_submission()

		frappe.set_user("Administrator")
		with patch("biqat_lms.grading.make_notification_logs") as make_logs:
			grade_assignment_submission(submission.name, "Pass")

		notification = make_logs.call_args[0][0]
		self.assertIn(self.profile.full_name, notification.subject)
		self.assertNotIn("Administrator", notification.subject)
		self.assertIsNone(notification.from_user)
		self.assertEqual(make_logs.call_args[0][1], [self.student_email])

	def test_invalid_grade_is_rejected(self):
		submission = self._create_assignment_submission()

		frappe.set_user("Administrator")
		with self.assertRaises(frappe.ValidationError):
			grade_assignment_submission(submission.name, "Excellent")

	# -- quiz grading -----------------------------------------------------

	def test_grading_an_open_ended_answer_rolls_up_the_score(self):
		"""Re-saving the parent would trip validate_if_max_attempts_exceeded, so
		the score roll-up is reproduced without a document save."""
		submission = self._create_open_ended_quiz_submission()
		result = frappe.db.get_value("LMS Quiz Result", {"parent": submission.name}, "name")

		frappe.set_user(self.instructor_email)
		grade_quiz_answer(result, 8, "Good reasoning.")

		stored = frappe.db.get_value(
			"LMS Quiz Result",
			result,
			["marks", "biqat_graded", "biqat_feedback", "biqat_attributed_instructor"],
			as_dict=True,
		)
		self.assertEqual(stored.marks, 8)
		self.assertEqual(stored.biqat_graded, 1)
		self.assertEqual(stored.biqat_feedback, "Good reasoning.")
		self.assertEqual(stored.biqat_attributed_instructor, self.profile.name)

		parent = frappe.db.get_value(
			"LMS Quiz Submission", submission.name, ["score", "percentage"], as_dict=True
		)
		self.assertEqual(parent.score, 8)
		self.assertEqual(parent.percentage, 80)

	def test_graded_answers_leave_the_queue(self):
		submission = self._create_open_ended_quiz_submission()
		result = frappe.db.get_value("LMS Quiz Result", {"parent": submission.name}, "name")

		frappe.set_user(self.instructor_email)
		grade_quiz_answer(result, 5)

		self.assertEqual([r for r in list_gradings()["rows"] if r["kind"] == "quiz"], [])

	def test_marks_cannot_exceed_the_allotted_total(self):
		submission = self._create_open_ended_quiz_submission()
		result = frappe.db.get_value("LMS Quiz Result", {"parent": submission.name}, "name")

		frappe.set_user(self.instructor_email)
		with self.assertRaises(frappe.ValidationError):
			grade_quiz_answer(result, 50)

	# -- notification preference -----------------------------------------

	def test_daily_summary_is_opt_in(self):
		submission = self._create_assignment_submission()
		doc = frappe.get_doc("LMS Assignment Submission", submission.name)

		with patch("biqat_lms.grading.frappe.sendmail") as sendmail:
			notify_instructor_of_assignment(doc)
			daily_summary()
		self.assertFalse(sendmail.called)

		frappe.db.set_value("Biqat Instructor Profile", self.profile.name, "notify_on_submission", 1)
		with patch("biqat_lms.grading.frappe.sendmail") as sendmail:
			daily_summary()

		self.assertTrue(sendmail.called)
		self.assertEqual(sendmail.call_args.kwargs["recipients"], [self.instructor_email])

	def test_instructor_can_mute_their_own_alerts(self):
		frappe.set_user(self.instructor_email)

		set_my_notification_preference(1)
		self.assertEqual(
			frappe.db.get_value("Biqat Instructor Profile", self.profile.name, "notify_on_submission"),
			1,
		)

		set_my_notification_preference(0)
		self.assertEqual(
			frappe.db.get_value("Biqat Instructor Profile", self.profile.name, "notify_on_submission"),
			0,
		)

	def test_credit_alone_never_grants_access(self):
		self.grant.enabled = 0
		self.grant.save()
		frappe.set_user(self.instructor_email)
		for role in ("LMS Student", "Course Creator", "Batch Evaluator"):
			with patch("biqat_lms.access.frappe.get_roles", return_value=[role]):
				with self.assertRaises(frappe.PermissionError):
					list_gradings()
		self.assertEqual(get_home_dashboard("Finance")["options"], ["Learning"])

	def test_change_of_contact_does_not_change_reviewer(self):
		self.profile.contact_email = self.outsider_email
		self.profile.save()
		frappe.set_user(self.outsider_email)
		with self.assertRaises(frappe.PermissionError):
			get_pending_count()
		frappe.set_user(self.instructor_email)
		self.assertEqual(get_home_dashboard()["workspace"], "Teaching")
		self.assertEqual(get_home_dashboard("Learning")["workspace"], "Teaching")

	def _add_group(self):
		batch = frappe.get_doc(
			{
				"doctype": "LMS Batch",
				"title": frappe.generate_hash(length=12),
				"description": "Test",
				"batch_details": "Test",
				"start_date": frappe.utils.today(),
				"end_date": frappe.utils.add_days(frappe.utils.today(), 7),
				"start_time": "10:00:00",
				"end_time": "11:00:00",
				"medium": "Online",
				"timezone": "Africa/Addis_Ababa",
				"courses": [{"course": self.course.name}],
			}
		).insert()
		frappe.get_doc(
			{"doctype": "LMS Batch Enrollment", "member": self.student_email, "batch": batch.name}
		).insert()
		return batch.name

	def test_academic_dashboard_tracks_active_batches_and_pending_work(self):
		group = self._add_group()
		frappe.db.set_value("LMS Batch", group, "published", 1)
		submission = self._create_assignment_submission()
		self._create_open_ended_quiz_submission()
		frappe.get_doc("User", self.outsider_email).add_roles("Moderator")
		frappe.set_user(self.outsider_email)
		report = get_home_dashboard("Academic")
		self.assertGreaterEqual(report["published_courses"], 2)
		row = next(r for r in report["outstanding"] if r["course"] == self.course.name)
		self.assertEqual(row["count"], 2)
		self.assertEqual(row["teachers"], ["Grading"])
		self.assertEqual(str(row["oldest"]), str(submission.creation))
		self.assertRaises(frappe.PermissionError, list_gradings)
		frappe.set_user("Administrator")
		frappe.db.set_value("LMS Batch", group, "start_date", frappe.utils.add_days(frappe.utils.today(), 1))
		self.assertEqual(get_home_dashboard("Academic")["batches"], report["batches"] - 1)

	def test_batch_boundaries_on_both_submission_types(self):
		legacy = self._create_assignment_submission()
		first = self._add_group()
		mine = self._create_assignment_submission()
		quiz = self._create_open_ended_quiz_submission()
		self.grant.batch = first
		self.grant.save()
		self._add_group()
		ambiguous = self._create_assignment_submission()
		second_quiz = self._create_open_ended_quiz_submission()
		self.assertEqual(mine.biqat_batch, first)
		self.assertFalse(ambiguous.biqat_batch)
		frappe.set_user(self.instructor_email)
		self.assertEqual(get_pending_count()["count"], 2)
		self.assertEqual({r["id"] for r in list_gradings()["rows"]}, {mine.name, quiz.result[0].name})
		for submission in (legacy, ambiguous):
			with self.assertRaises(frappe.PermissionError):
				grade_assignment_submission(submission.name, "Pass")
		with self.assertRaises(frappe.PermissionError):
			grade_quiz_answer(second_quiz.result[0].name, 10)
		grade_assignment_submission(mine.name, "Pass")
		grade_quiz_answer(quiz.result[0].name, 7)

	def test_reviewer_cannot_mark_their_own_work(self):
		submission = self._create_assignment_submission()
		self.grant.teacher = self.student_email
		self.grant.save()
		frappe.set_user(self.student_email)
		self.assertEqual(get_pending_count()["count"], 0)
		with self.assertRaises(frappe.PermissionError):
			grade_assignment_submission(submission.name, "Pass")

	def test_regrade_to_zero_and_feedback_visibility(self):
		submission = self._create_open_ended_quiz_submission()
		frappe.set_user(self.instructor_email)
		grade_quiz_answer(submission.result[0].name, 7)
		grade_quiz_answer(submission.result[0].name, 0, "Please revise")
		self.assertEqual(frappe.db.get_value("LMS Quiz Submission", submission.name, "percentage"), 0)
		self.assertEqual(my_feedback(), [])
		frappe.set_user(self.student_email)
		self.assertEqual(my_feedback()[0].feedback, "Please revise")

	def test_finance_is_separate_from_grading(self):
		frappe.get_doc("User", self.outsider_email).add_roles("Biqat Finance Officer")
		frappe.set_user(self.outsider_email)
		self.assertEqual(get_home_dashboard()["options"], ["Finance"])
		with self.assertRaises(frappe.PermissionError):
			list_gradings()
		frappe.set_user(self.instructor_email)
		with self.assertRaises(frappe.PermissionError):
			payments()

	def test_native_submission_access_is_private(self):
		frappe.set_user(self.student_email)
		doc = self._create_assignment_submission()
		frappe.set_user("Administrator")
		frappe.get_doc("User", self.outsider_email).add_roles("Batch Evaluator")
		frappe.set_user(self.outsider_email)
		self.assertFalse(frappe.has_permission(doc.doctype, "read", doc=doc))
		self.assertEqual(frappe.get_list(doc.doctype, filters={"name": doc.name}), [])
		frappe.set_user(self.student_email)
		self.assertTrue(frappe.has_permission(doc.doctype, "read", doc=doc))

	def test_author_must_submit_draft_for_review(self):
		self.course.published = 0
		self.course.status = "In Progress"
		self.course.append("instructors", {"instructor": self.instructor_email})
		self.course.save()
		frappe.set_user(self.instructor_email)
		review_course(self.course.name, "submit")
		with self.assertRaises(frappe.PermissionError):
			review_course(self.course.name, "publish")
		frappe.set_user("Administrator")
		review_course(self.course.name, "publish")
		self.assertEqual(frappe.db.get_value("LMS Course", self.course.name, "published"), 1)

	def test_attachment_requires_review_access_and_learner_ownership(self):
		from biqat_lms.grading import download_assignment

		doc = self._create_assignment_submission()
		file = frappe.get_doc(
			{
				"doctype": "File",
				"is_private": 1,
				"file_name": "sample.txt",
				"content": frappe.generate_hash(length=24),
			}
		).insert(ignore_permissions=True)
		self.addCleanup(file.delete, ignore_permissions=True)
		frappe.db.set_value(doc.doctype, doc.name, "assignment_attachment", file.file_url)
		frappe.set_user(self.instructor_email)
		with self.assertRaises(frappe.PermissionError):
			download_assignment(doc.name)
		frappe.db.set_value("File", file.name, "owner", self.student_email)
		download_assignment(doc.name)
		self.assertEqual(frappe.local.response.filename, file.file_name)
		frappe.set_user(self.outsider_email)
		with self.assertRaises(frappe.PermissionError):
			download_assignment(doc.name)
		frappe.set_user("Administrator")

	def test_reconciliation_is_independent_and_does_not_issue_a_seat(self):
		from biqat_lms.workspaces import reconcile

		row = frappe.get_doc(
			{
				"doctype": "LMS Payment",
				"member": self.student_email,
				"amount": 500,
				"currency": "ETB",
				"billing_name": "Test",
				"payment_for_document_type": "LMS Course",
				"payment_for_document": self.course.name,
				"payment_received": 0,
			}
		)
		row.insert(ignore_permissions=True, ignore_mandatory=True)
		frappe.get_doc("User", self.outsider_email).add_roles("Biqat Finance Officer")
		frappe.set_user(self.outsider_email)
		with self.assertRaises(frappe.PermissionError):
			reconcile(row.name)
		day = str(row.creation)[:10]
		params = {"course": self.course.name, "from_date": day, "to_date": day}
		self.assertEqual(payments(**params, search=self.student_email)["pending"], 1)
		self.assertEqual(payments(**params, state="received")["total"], 0)
		self.assertRaises(frappe.ValidationError, payments, from_date="2026-02-02", to_date="2026-02-01")
		frappe.db.set_value("LMS Payment", row.name, "payment_received", 1)
		report = payments(**params, search=row.name)
		self.assertEqual(report["amounts"], [{"currency": "ETB", "amount": 500}])
		self.assertEqual(report["unreconciled"], 1)
		self.assertEqual(report["issues"], 1)
		self.assertEqual(report["rows"][0].title, self.course.title)
		reconcile(row.name)
		self.assertEqual(payments(**params)["unreconciled"], 0)
		self.assertEqual(payments(**params)["issues"], 1)
		frappe.db.set_value("LMS Payment", row.name, "payment_for_certificate", 1)
		self.assertEqual(payments(**params)["issues"], 0)
		with self.assertRaises(frappe.ValidationError):
			reconcile(row.name)
		self.assertEqual(
			frappe.db.get_value("LMS Payment", row.name, "biqat_checked_by"), self.outsider_email
		)
		self.assertFalse(
			frappe.db.exists("LMS Enrollment", {"course": self.course.name, "member": self.student_email})
		)

	def test_creator_role_is_not_ownership(self):
		frappe.get_doc("User", self.outsider_email).add_roles("Course Creator")
		frappe.set_user(self.outsider_email)
		self.assertFalse(frappe.has_permission("LMS Course", "write", doc=self.course))
		with self.assertRaises(frappe.PermissionError):
			list_gradings()

	def test_student_form_submission_resolves_course_on_server(self):
		a = frappe.get_doc(
			{
				"doctype": "LMS Assignment",
				"title": frappe.generate_hash(length=12),
				"type": "Text",
				"question": "Draft the clause.",
				"course": self.course.name,
			}
		).insert()
		frappe.set_user(self.student_email)
		doc = frappe.get_doc(
			{
				"doctype": "LMS Assignment Submission",
				"assignment": a.name,
				"member": self.student_email,
				"answer": "My draft",
			}
		).insert()
		self.assertEqual(doc.course, self.course.name)
		frappe.set_user(self.instructor_email)
		self.assertEqual(list_gradings()["rows"][0]["id"], doc.name)

	def test_grouped_marks(self):
		doc = self._create_open_ended_quiz_submission()
		second = frappe.copy_doc(doc.result[0])
		second.parent = doc.name
		second.idx = 2
		second.db_insert()
		frappe.set_user(self.instructor_email)
		first = doc.result[0].name
		self.assertEqual(get_pending_count()["count"], 1)
		self.assertRaises(frappe.ValidationError, grade_quiz_answer, first, "")
		grade_quiz_answer(first, 7)
		row = list_gradings()["rows"][0]
		self.assertEqual(row["remaining"], 1)
		self.assertEqual(len(row["answers"]), 2)
		self.assertIsNone(row["answers"][1]["marks"])
		grade_quiz_answer(second.name, 0)
		self.assertEqual(get_pending_count()["count"], 0)
		self.assertEqual(list_gradings(status="graded")["total"], 1)

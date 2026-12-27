from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase
from werkzeug.test import EnvironBuilder
from werkzeug.wrappers import Request

from biqat_lms import accounts
from biqat_lms.access import FINANCE, current_grader
from biqat_lms.api import get_chart_details, get_sidebar_settings
from biqat_lms.home_dashboard import get_home_dashboard
from biqat_lms.members import create_member, save_role


class TestAccounts(FrappeTestCase):
	def setUp(self):
		super().setUp()
		frappe.set_user("Administrator")
		self.addCleanup(frappe.set_user, "Administrator")
		self.addCleanup(frappe.flags.pop, "biqat_google_login", None)
		self.addCleanup(frappe.flags.pop, "redirect_location", None)
		self.addCleanup(setattr, frappe.local, "request", getattr(frappe.local, "request", None))
		frappe.local.request = Request(EnvironBuilder(path="/login").get_environ())
		self.enterContext(patch.dict(frappe.conf, biqat_separate_login=1))
		self.email = f"account-{frappe.generate_hash(length=9)}@example.org"
		self.enterContext(patch("frappe.core.doctype.user.user.User.send_welcome_mail_to_user"))

	def test_invite(self):
		create_member(self.email, [FINANCE])
		doc = frappe.get_doc("User", self.email)
		self.assertTrue(doc.send_welcome_email)
		self.assertEqual({r.role for r in doc.roles}, {FINANCE})
		accounts.check_login(frappe._dict(user=self.email))
		self.assertRaises(frappe.ValidationError, save_role, self.email, "LMS Student", 1)
		self.assertRaises(frappe.PermissionError, accounts.learner_record, frappe._dict(member=self.email))
		self.assertRaises(frappe.ValidationError, create_member, self.email, ["Moderator"])

	def test_google_blocks_staff_before_link(self):
		create_member(self.email, ["Course Creator"])
		info = {"email": self.email.upper(), "email_verified": True}
		with (
			patch("frappe.utils.oauth.get_info_via_oauth", return_value=info),
			patch("frappe.utils.oauth.consume_oauth_state", return_value="/lms"),
			patch("frappe.utils.oauth.login_oauth_user") as login,
		):
			self.assertRaises(frappe.Redirect, accounts.google_login, "code", "state")
			login.assert_not_called()
			self.assertEqual(frappe.flags.redirect_location, "/login?biqat_staff_email=1")

	def test_student(self):
		create_member(self.email, [])
		self.assertRaises(frappe.ValidationError, save_role, self.email, "Moderator", 1)
		self.assertRaises(frappe.AuthenticationError, accounts.check_login, frappe._dict(user=self.email))
		with (
			patch("frappe.utils.oauth.get_info_via_oauth", return_value={"email": self.email, "verified_email": True}),
			patch("frappe.utils.oauth.login_oauth_user") as login,
		):
			accounts.google_login("code", "state")
			login.assert_called_once()
			accounts.check_login(frappe._dict(user=self.email))
		frappe.set_user(self.email)
		self.assertFalse(get_sidebar_settings()["statistics"])
		self.assertRaises(frappe.PermissionError, get_chart_details)
		self.assertEqual(get_home_dashboard("Finance")["options"], ["Learning"])

	def test_moderator(self):
		create_member(self.email, ["Moderator"])
		frappe.set_user(self.email)
		self.assertIsNone(current_grader())
		self.assertEqual(get_home_dashboard()["options"], ["Academic"])
		self.assertRaises(frappe.PermissionError, create_member, "another@example.org", [FINANCE])
		self.assertFalse(frappe.get_doc("LMS Settings").has_permission("write"))

	def test_login_template(self):
		from frappe.website.page_renderers.template_page import TemplatePage

		frappe.set_user("Guest")
		frappe.local.form_dict = frappe._dict()
		self.assertIn("sign_in.js", TemplatePage("login").get_html())

	def test_creator_owns_draft_and_grading(self):
		from biqat_lms.workspaces import review_course

		create_member(self.email, ["Course Creator"])
		frappe.set_user(self.email)
		doc = frappe.get_doc({
			"doctype": "LMS Course", "title": "Draft " + frappe.generate_hash(length=7),
			"description": "Course material", "short_introduction": "Summary",
		}).insert()
		self.assertEqual([r.instructor for r in doc.instructors], [self.email])
		self.assertEqual(current_grader().grants[0].course, doc.name)
		dashboard = get_home_dashboard()
		self.assertTrue(dashboard["can_create"])
		card = dashboard["courses"][0]
		self.assertEqual(card.short_introduction, "Summary")
		self.assertTrue(card.instructors)
		self.assertTrue(card.editor)
		self.assertIn("card_gradient", card)
		self.assertIn("lessons", card)
		review_course(doc.name, "submit")
		self.assertRaises(frappe.PermissionError, review_course, doc.name, "publish")
		frappe.set_user("Administrator")
		review_course(doc.name, "publish")
		self.assertTrue(doc.reload().published)

	def test_assisted_creation(self):
		from biqat_lms.teaching import check_editor_action
		from biqat_lms.workspaces import review_course

		create_member(self.email, ["Course Creator"])
		course = frappe.get_doc({
			"doctype": "LMS Course", "title": "Assisted " + frappe.generate_hash(length=7),
			"description": "Material", "short_introduction": "Overview",
			"instructors": [{"instructor": self.email}],
		}).insert()
		frappe.set_user(self.email)
		self.assertEqual(current_grader().grants[0].course, course.name)
		review_course(course.name, "submit")
		first = course.reload().biqat_review_submitted_at
		self.assertTrue(first)
		frappe.set_user("Administrator")
		course.short_introduction = "Revised"
		course.save()
		self.assertEqual(course.reload().biqat_review_submitted_at, first)
		reviewer = "review-" + self.email
		create_member(reviewer, ["Moderator"])
		frappe.set_user(reviewer)
		self.assertFalse(course.has_permission("write"))
		self.assertRaises(frappe.PermissionError, check_editor_action, "lms.lms.api.delete_member")
		review_course(course.name, "return")
		self.assertTrue(course.reload().biqat_changes_requested)
		frappe.set_user(self.email)
		review_course(course.name, "submit")
		frappe.set_user(reviewer)
		row = next(r for r in get_home_dashboard()["reviews"] if r.name == course.name)
		self.assertGreater(row.submitted_at, first)
		self.assertEqual(row.instructors, [frappe.db.get_value("User", self.email, "full_name")])
		review_course(course.name, "publish")
		self.assertTrue(course.reload().published)

	def test_assisted_grader_cannot_edit(self):
		from biqat_lms.teaching import editor

		create_member(self.email, ["Batch Evaluator"])
		course = frappe.get_doc({
			"doctype": "LMS Course", "title": "Grading " + frappe.generate_hash(length=7),
			"description": "Material", "short_introduction": "Overview",
			"instructors": [{"instructor": self.email}],
		}).insert()
		frappe.set_user(self.email)
		self.assertFalse(editor(course.name, self.email))
		self.assertEqual(current_grader().grants[0].course, course.name)

	def test_existing_course_graders(self):
		from biqat_lms.teaching import course_graders, editor, save_course_graders

		create_member(self.email, ["Batch Evaluator"])
		course = frappe.get_doc({
			"doctype": "LMS Course", "title": "Legacy " + frappe.generate_hash(length=7),
			"description": "Material", "short_introduction": "Overview",
		}).insert().name
		self.assertEqual(course_graders(course)["selected"], [])
		self.assertRaises(frappe.ValidationError, save_course_graders, course, ["Guest"], [])
		self.assertEqual(save_course_graders(course, [self.email], [])["selected"], [self.email])
		self.assertRaises(frappe.ValidationError, save_course_graders, course, [], [])
		save_course_graders(course, [self.email], [self.email])
		frappe.set_user(self.email)
		self.assertFalse(editor(course, self.email))
		self.assertEqual(len(current_grader().grants), 1)
		self.assertEqual(get_home_dashboard()["courses"][0].name, course)
		self.assertEqual(get_home_dashboard()["courses"][0].pending, 0)
		self.assertRaises(frappe.PermissionError, course_graders, course)
		self.assertRaises(frappe.PermissionError, save_course_graders, course, [], [self.email])
		frappe.set_user("Administrator")
		save_course_graders(course, [], [self.email])
		frappe.set_user(self.email)
		self.assertFalse(current_grader())
		self.assertEqual(get_home_dashboard()["courses"], [])

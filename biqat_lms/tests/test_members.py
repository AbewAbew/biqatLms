import frappe
from frappe.tests.utils import FrappeTestCase
from werkzeug.test import EnvironBuilder
from werkzeug.wrappers import Request, Response

from biqat_lms.access import FINANCE
from biqat_lms.grading import get_grading_context
from biqat_lms.home_dashboard import get_home_dashboard
from biqat_lms.members import get_members, get_roles, save_role
from biqat_lms.navigation import login_destination, new_session, website_home


class TestMemberSettings(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.addCleanup(frappe.set_user, "Administrator")
		self.user = f"biqat-{frappe.generate_hash(length=9)}@example.org"
		frappe.get_doc(
			{
				"doctype": "User",
				"email": self.user,
				"first_name": "Officer",
				"send_welcome_email": 0,
				"enabled": 1,
				"user_type": "Website User",
			}
		).insert()

	def test_desk_finance_user_is_visible_and_editable_in_lms(self):
		frappe.get_doc("User", self.user).add_roles(FINANCE)
		self.assertTrue(get_roles(self.user)["finance"])
		result = get_members(role=FINANCE, search=self.user)
		self.assertEqual([m.name for m in result], [self.user])
		self.assertIn(FINANCE, result[0].roles)
		save_role(self.user, FINANCE, 0)
		self.assertFalse(get_roles(self.user)["finance"])
		self.assertFalse(get_members(role=FINANCE, search=self.user))
		self.assertIn("LMS Student", frappe.get_roles(self.user))
		frappe.set_user(self.user)
		self.assertEqual(get_home_dashboard("Finance")["workspace"], "Learning")

	def test_lms_finance_is_visible_in_desk_without_academic_access(self):
		save_role(self.user, FINANCE, 1)
		self.assertIn(FINANCE, [r.role for r in frappe.get_doc("User", self.user).roles])
		self.assertEqual(frappe.db.get_value("User", self.user, "user_type"), "Website User")
		frappe.set_user(self.user)
		self.assertEqual(get_home_dashboard()["workspace"], "Finance")
		self.assertEqual(get_home_dashboard("Academic")["options"], ["Finance", "Learning"])
		self.assertIsNone(get_grading_context())
		self.assertRaises(frappe.PermissionError, get_members)
		self.assertRaises(frappe.PermissionError, save_role, self.user, "Moderator", 1)

	def test_native_roles_and_combined_account(self):
		for role, expected in (
			("Batch Evaluator", "Teaching"),
			("Course Creator", "Teaching"),
			("Moderator", "Academic"),
			(FINANCE, "Academic"),
		):
			save_role(self.user, role, 1)
			frappe.set_user(self.user)
			self.assertEqual(get_home_dashboard()["workspace"], expected)
			frappe.set_user("Administrator")
		self.assertTrue(frappe.db.exists("Course Evaluator", {"evaluator": self.user}))
		save_role(self.user, "Batch Evaluator", 0)
		self.assertFalse(frappe.db.exists("Course Evaluator", {"evaluator": self.user}))
		frappe.set_user(self.user)
		self.assertEqual(get_home_dashboard()["options"], ["Academic", "Teaching", "Finance", "Learning"])

	def test_moderator_cannot_promote_and_invalid_roles_are_rejected(self):
		self.assertRaises(frappe.ValidationError, save_role, self.user, "System Manager", 1)
		self.assertRaises(frappe.ValidationError, save_role, "Guest", FINANCE, 1)
		self.assertRaises(frappe.ValidationError, get_members, role="System Manager")
		save_role(self.user, "Moderator", 1)
		frappe.set_user(self.user)
		self.assertRaises(frappe.PermissionError, save_role, self.user, FINANCE, 1)
		self.assertNotIn(FINANCE, frappe.get_roles())

	def test_login_defaults_and_deep_links(self):
		frappe.set_user(self.user)
		self.assertEqual(website_home("Guest"), "menbere-tsehay")
		route = "/" + website_home(self.user)
		self.assertEqual(route, "/" + (frappe.conf.get("lms_path") or "lms").strip("/"))
		new_session(frappe._dict(user=self.user))
		self.addCleanup(frappe.flags.pop, "biqat_signed_in", None)
		login = Request(EnvironBuilder(path="/api/method/login").get_environ())
		for message in ["No App", "Logged In", "Password Reset"]:
			response = Response(
				frappe.as_json({"message": message, "home_page": "/menbere-tsehay"}),
				mimetype="application/json",
			)
			login_destination(login, response)
			self.assertEqual(
				response.get_json()["home_page"], "/menbere-tsehay" if message == "Password Reset" else route
			)
		google = Request(
			EnvironBuilder(
				path="/api/method/frappe.integrations.oauth2_logins.login_via_google"
			).get_environ()
		)
		for location in ["/me", "/app", "/menbere-tsehay", route + "/courses/example"]:
			response = Response(status=302, headers={"Location": location})
			login_destination(google, response)
			self.assertEqual(response.location, location if location.endswith("/example") else route)

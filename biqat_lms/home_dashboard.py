import frappe
from frappe import _
from frappe.utils import flt
from lms.lms.api import get_streak_info

from biqat_lms.workspaces import get_workspace, workspace_options


@frappe.whitelist()
def get_home_dashboard(workspace: str | None = None):
	"""Only resolve workspaces available to the authenticated account."""
	user = frappe.session.user
	if user == "Guest":
		frappe.throw(_("Please log in to view your learning dashboard."), frappe.PermissionError)

	options = workspace_options(user)
	current = workspace if workspace in options else options[0]
	summary = {
		"native_staff": bool(
			{"Moderator", "Course Creator", "Batch Evaluator"}.intersection(frappe.get_roles(user))
		),
		"show": True,
		"user": user,
		"workspace": current,
		"options": options,
		"full_name": frappe.db.get_value("User", user, "full_name") or user,
		"username": frappe.db.get_value("User", user, "username") or user,
	}
	if current != "Learning":
		return {**summary, **get_workspace(current, user)}

	enrollments = frappe.get_all(
		"LMS Enrollment",
		filters={"member": user},
		fields=["progress"],
	)
	enrolled_courses = len(enrollments)
	completed_courses = sum(flt(row.progress) >= 100 for row in enrollments)
	completion_percent = (
		min(round((completed_courses / enrolled_courses) * 100), 100) if enrolled_courses else 0
	)

	streak = get_streak_info()
	return {
		**summary,
		"learning": frappe.db.sql(
			"""SELECT c.name, c.title, e.progress FROM `tabLMS Enrollment` e
			JOIN `tabLMS Course` c ON c.name=e.course WHERE e.member=%s
			ORDER BY e.modified DESC LIMIT 8""",
			user,
			as_dict=True,
		),
		"enrolled_courses": enrolled_courses,
		"completed_courses": completed_courses,
		"completion_percent": completion_percent,
		"certificates": frappe.db.count("LMS Certificate", {"member": user}),
		"batches": frappe.db.count("LMS Batch Enrollment", {"member": user}),
		"current_streak": streak.get("current_streak", 0),
		"longest_streak": streak.get("longest_streak", 0),
	}

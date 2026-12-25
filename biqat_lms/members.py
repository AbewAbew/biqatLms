"""LMS member settings use the same User roles as Desk."""

import frappe
from frappe import _

from biqat_lms.access import FINANCE, academic

ROLE_FIELDS = {
	"lms_student": "LMS Student",
	"course_creator": "Course Creator",
	"batch_evaluator": "Batch Evaluator",
	"moderator": "Moderator",
	"finance": FINANCE,
}


def _can_manage_staff():
	return frappe.session.user == "Administrator" or "System Manager" in frappe.get_roles()


def _require_manager():
	if not academic(frappe.session.user):
		frappe.throw(_("User management access required."), frappe.PermissionError)


@frappe.whitelist()
def get_members(start: int = 0, search: str | None = None, role: str = "All"):
	_require_manager()
	if role != "All" and role not in ROLE_FIELDS.values():
		frappe.throw(_("Invalid role filter."))
	filters = [["enabled", "=", 1], ["name", "not in", ["Administrator", "Guest"]]]
	if role != "All":
		filters.append(["Has Role", "role", "=", role])
	members = frappe.get_all(
		"User",
		filters=filters,
		or_filters={k: ["like", f"%{search}%"] for k in ("email", "full_name")} if search else {},
		fields=["name", "full_name", "user_image", "username", "last_active"],
		page_length=20,
		start=max(0, start),
		order_by="`tabUser`.`modified` desc, `tabUser`.`name`",
	)
	if members:
		by_name = {member.name: member for member in members}
		for member in members:
			member.roles = []
		for row in frappe.get_all(
			"Has Role",
			filters={
				"parenttype": "User",
				"parent": ["in", list(by_name)],
				"role": ["in", list(ROLE_FIELDS.values())],
			},
			fields=["parent", "role"],
			order_by="idx",
		):
			by_name[row.parent].roles.append(row.role)
	return members


@frappe.whitelist()
def get_roles(name: str):
	_require_manager()
	roles = frappe.get_roles(name)
	return {key: role in roles for key, role in ROLE_FIELDS.items()}


@frappe.whitelist(methods=["POST"])
def save_role(user: str, role: str, value: int):
	_require_manager()
	if role not in ROLE_FIELDS.values() or user in {"Guest", "Administrator"} or value not in (0, 1):
		frappe.throw(_("Invalid member or role."))
	if not _can_manage_staff():
		if role != "LMS Student":
			frappe.throw(_("Ask an administrator to change staff roles."), frappe.PermissionError)
		from lms.lms.api import save_role as native_save_role

		return native_save_role(user, role, value)

	doc = frappe.get_doc("User", user, for_update=True)
	if doc.role_profile_name:
		frappe.throw(_("This account uses a Role Profile. Update it in Desk."))
	if value:
		doc.add_roles(role)
	else:
		doc.remove_roles(role)
	frappe.clear_cache(user=user)
	if (role in frappe.get_roles(user)) != bool(value):
		frappe.throw(_("The selected role could not be updated. Check the role in Desk."))
	if role == "Batch Evaluator":
		# Match the LMS evaluator lifecycle for both administrators and System Managers.
		if value and not frappe.db.exists("Course Evaluator", {"evaluator": user}):
			frappe.get_doc({"doctype": "Course Evaluator", "evaluator": user}).insert(ignore_permissions=True)
		elif not value:
			frappe.db.delete("Course Evaluator", {"evaluator": user})
	return True

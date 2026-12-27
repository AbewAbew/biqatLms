"""A new course has one responsible teacher. Public credit never grants access."""

import frappe
from frappe import _

from biqat_lms.access import ASSIGNMENT, administrator, assignments


def editor(course, user):
	return administrator(user) or bool(course and frappe.db.exists(
		"Course Instructor", {"parenttype": "LMS Course", "parent": course, "instructor": user}
	))


def prepare_course(doc, method=None):
	user = frappe.session.user
	if not doc.is_new():
		if administrator(user) or doc.flags.biqat_review:
			return
		old = doc.get_doc_before_save()
		if not editor(doc.name, user) or (old and
			[r.instructor for r in doc.instructors] != [r.instructor for r in old.instructors]):
			frappe.throw(_("Only administrators can change course instructors."), frappe.PermissionError)
		return
	if not administrator(user):
		if "Course Creator" not in frappe.get_roles(user):
			frappe.throw(_("Course author access required."), frappe.PermissionError)
		doc.set("instructors", [{"instructor": user}])
	# Native Course Instructor rows grant editing rights. Keep grading-only
	# selections for after_insert without writing them into that table.
	doc.flags.biqat_teachers = list(dict.fromkeys(r.instructor for r in doc.instructors))
	editors = [r for r in doc.instructors if administrator(r.instructor)
		or "Course Creator" in frappe.get_roles(r.instructor)]
	doc.set("instructors", editors or [{"instructor": user}])


def assign_creator(doc, method=None):
	for teacher in doc.flags.biqat_teachers:
		if not teacher or administrator(teacher):
			continue
		if not {"Course Creator", "Batch Evaluator"}.intersection(frappe.get_roles(teacher)):
			frappe.throw(_("Select a teaching account for this course."))
		# Serialize first-time profile creation for this teacher across simultaneous drafts.
		name = frappe.db.get_value("User", teacher, "full_name", for_update=True)
		grants = assignments(teacher)
		if grants:
			profile = frappe.get_doc("Biqat Instructor Profile", grants[0].profile)
		else:
			profile = frappe.new_doc("Biqat Instructor Profile")
			profile.full_name = name
			profile.enabled = 1
		profile.append("courses", {"course": doc.name, "role": "Instructor"})
		profile.save(ignore_permissions=True)
		frappe.get_doc({
			"doctype": ASSIGNMENT, "profile": profile.name, "teacher": teacher,
			"course": doc.name, "enabled": 1,
		}).insert(ignore_permissions=True)


def content_permission(doc, user=None, ptype=None):
	user = user or frappe.session.user
	if ptype in {"write", "create", "delete", "share", "submit", "cancel"} and not administrator(user):
		if "Moderator" in frappe.get_roles(user) and not editor(doc.get("course"), user):
			return False


def check_editor_action(cmd):
	"""The upstream chapter reorder and deletion methods also write directly to the database."""
	if not cmd.startswith("lms.lms.api.") or administrator(frappe.session.user):
		return
	action = cmd.rsplit(".", 1)[1]
	args = frappe.form_dict
	user = frappe.session.user
	if action == "update_meta_info" and args.meta_type == "courses" and editor(args.route, user):
		return
	if action in {"clear_demo_data", "delete_member", "update_sidebar_item", "delete_sidebar_item",
	              "save_evaluator_role", "update_meta_info"}:
		if not administrator(user):
			frappe.throw(_("Administrator access required."), frappe.PermissionError)
		return
	if action not in {"delete_lesson", "create_lesson", "update_lesson_index",
	                  "update_chapter_index", "upsert_chapter", "delete_chapter", "delete_course"}:
		return
	courses = [args.course] if args.course else []
	for field in ("chapter", "sourceChapter", "targetChapter", "name"):
		if args.get(field):
			courses.append(frappe.db.get_value("Course Chapter", args[field], "course"))
	if not courses or not all(editor(course, user) for course in courses):
		frappe.throw(_("Only assigned course editors may change these lessons."), frappe.PermissionError)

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
		grant_course(doc.name, teacher, public_credit=True)


def grant_course(course, teacher, public_credit=False):
	# Serialize first-time profile creation across simultaneous assignments.
	name = frappe.db.get_value("User", teacher, "full_name", for_update=True)
	profile_id = frappe.db.get_value(ASSIGNMENT, {"teacher": teacher, "enabled": 1}, "profile")
	if not profile_id:
		profile_id = frappe.db.get_value(ASSIGNMENT, {"teacher": teacher}, "profile", order_by="modified desc")
	if profile_id:
		profile = frappe.get_doc("Biqat Instructor Profile", profile_id)
	else:
		profile = frappe.new_doc("Biqat Instructor Profile")
		profile.full_name = name
		profile.enabled = 1
	if public_credit and not any(row.course == course for row in profile.courses):
		profile.append("courses", {"course": course, "role": "Instructor"})
	if public_credit or profile.is_new():
		profile.save(ignore_permissions=True)
	frappe.get_doc({
		"doctype": ASSIGNMENT, "profile": profile.name, "teacher": teacher,
		"course": course, "enabled": 1,
	}).insert(ignore_permissions=True)


def _check_manager(course, lock=False):
	if not administrator(frappe.session.user):
		frappe.throw(_("Only administrators can assign graders."), frappe.PermissionError)
	if not frappe.db.get_value("LMS Course", course, "name", for_update=lock):
		frappe.throw(_("Course not found."), frappe.DoesNotExistError)


def _course_grants(course):
	return frappe.get_all(ASSIGNMENT, filters={"course": course, "enabled": 1},
		fields=["name", "teacher", "batch"], order_by="teacher")


def _eligible_teachers():
	return frappe.db.sql("""
		SELECT DISTINCT u.name, u.full_name
		FROM tabUser u JOIN `tabHas Role` r ON r.parent=u.name AND r.parenttype='User'
		WHERE u.enabled=1 AND u.name NOT IN ('Guest','Administrator')
		AND r.role IN ('Batch Evaluator','Course Creator')
		ORDER BY u.full_name, u.name
	""", as_dict=True)


@frappe.whitelist()
def course_graders(course: str):
	"""Keep public profiles and batch-only grants separate from whole-course access."""
	_check_manager(course)
	grants = _course_grants(course)
	selected = [r.teacher for r in grants if not r.batch]
	restricted = {r.teacher for r in grants if r.batch}
	options = {u.name: f"{u.full_name} ({u.name})" for u in _eligible_teachers() if u.name not in restricted}
	for teacher in selected:
		options.setdefault(teacher, teacher)
	return {
		"selected": selected,
		"options": [{"value": key, "label": label} for key, label in options.items()],
		"restricted": sorted(restricted),
	}


@frappe.whitelist(methods=["POST"])
def save_course_graders(course: str, teachers: list[str], previous: list[str]):
	_check_manager(course, lock=True)
	grants = _course_grants(course)
	current = {r.teacher: r.name for r in grants if not r.batch}
	if set(previous) != set(current):
		frappe.throw(_("Grading access has changed. Refresh the page and try again."))
	added = set(teachers) - current.keys()
	eligible = {u.name for u in _eligible_teachers()}
	if added - eligible or added.intersection(r.teacher for r in grants if r.batch):
		frappe.throw(_("Choose an enabled teaching account without a batch restriction."))
	for teacher in sorted(added):
		grant_course(course, teacher)
	for teacher in current.keys() - set(teachers):
		grant = frappe.get_doc(ASSIGNMENT, current[teacher])
		grant.enabled = 0
		grant.save()
	return course_graders(course)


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

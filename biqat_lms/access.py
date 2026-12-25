"""Access to Biqat reviews is granted independently of public teaching credit."""

import frappe
from frappe import _

ACADEMIC = {"System Manager", "Moderator"}
FINANCE = "Biqat Finance Officer"
ASSIGNMENT = "Biqat Teaching Assignment"


def install_roles():
	if not frappe.db.exists("Role", FINANCE):
		frappe.get_doc({"doctype": "Role", "role_name": FINANCE, "desk_access": 0}).insert(
			ignore_permissions=True
		)


def review_existing_access():
	"""Bench-only inventory for the operator. Never promote users based on an email match."""
	return {
		"previous_email_matches": frappe.db.sql(
			"""SELECT u.name AS teacher, p.name AS profile, c.course
			FROM `tabBiqat Instructor Profile` p
			JOIN `tabUser` u ON u.email=p.contact_email AND u.enabled=1
			JOIN `tabBiqat Instructor Course` c ON c.parent=p.name
			WHERE p.enabled=1 AND p.contact_email!='' ORDER BY u.name, c.course""",
			as_dict=True,
		),
		"previous_privileged_roles": frappe.get_all(
			"Has Role",
			filters={"parenttype": "User", "role": ["in", ["Course Creator", "Batch Evaluator"]]},
			fields=["parent", "role"],
		),
	}


def academic(user):
	return user == "Administrator" or bool(ACADEMIC.intersection(frappe.get_roles(user)))


def assignments(user):
	# Ignore grants for disabled profiles and batches which have dropped the course.
	return frappe.db.sql(
		"""SELECT a.profile, a.course, a.batch FROM `tabBiqat Teaching Assignment` a
		JOIN `tabBiqat Instructor Profile` p ON p.name=a.profile AND p.enabled=1
		JOIN `tabUser` u ON u.name=a.teacher AND u.enabled=1
		WHERE a.teacher=%s AND a.enabled=1 AND
		(IFNULL(a.batch, '')='' OR EXISTS (SELECT 1 FROM `tabBatch Course` bc
		WHERE bc.parent=a.batch AND bc.parenttype='LMS Batch' AND bc.course=a.course))""",
		(user,),
		as_dict=True,
	)


def resolve_grader():
	user = frappe.session.user
	if user and user != "Guest":
		if academic(user):
			return frappe._dict(kind="staff", profile=None, user=user)
		grants = assignments(user)
		if grants and len({r.profile for r in grants}) == 1:
			return frappe._dict(kind="instructor", user=user, profile=grants[0].profile, grants=grants)
	frappe.throw(_("You do not have permission to grade submissions."), frappe.PermissionError)


def assert_review(grader, submission):
	if submission.member == grader.user:
		frappe.throw(_("You cannot grade your own work."), frappe.PermissionError)
	if grader.kind == "staff":
		return
	if not any(
		r.course == submission.course and (not r.batch or r.batch == submission.biqat_batch)
		for r in grader.grants
	):
		frappe.throw(_("This submission is outside your teaching assignment."), frappe.PermissionError)


def review_condition(grader, table):
	# table comes only from the two fixed queries in grading.py.
	condition = f"{table}.member != {frappe.db.escape(grader.user)}"
	if grader.kind == "staff":
		return condition
	terms = []
	for grant in grader.grants:
		term = f"{table}.course = {frappe.db.escape(grant.course)}"
		if grant.batch:
			term += f" AND {table}.biqat_batch = {frappe.db.escape(grant.batch)}"
		terms.append(f"({term})")
	return condition + " AND (" + (" OR ".join(terms) or "0=1") + ")"


def capture_batch(doc, method=None):
	"""Freeze scope at submission. Never infer historical groups from today's roster."""
	if doc.doctype == "LMS Assignment Submission":
		doc.course = frappe.db.get_value("LMS Assignment", doc.assignment, "course")
		if not doc.course and doc.lesson and academic(frappe.session.user):
			doc.course = frappe.db.get_value("Course Lesson", doc.lesson, "course")
		if not academic(frappe.session.user):
			if doc.member and doc.member != frappe.session.user:
				frappe.throw(_("Submit only your own work."), frappe.PermissionError)
			doc.member = frappe.session.user
			doc.status = "Not Graded"
			doc.comments = doc.evaluator = doc.biqat_graded_by = doc.biqat_attributed_instructor = None
	else:
		doc.course = frappe.db.get_value("LMS Quiz", doc.quiz, "course")
	doc.biqat_batch = None
	if not doc.course or not doc.member:
		return
	batches = frappe.db.sql(
		"""SELECT DISTINCT e.batch FROM `tabLMS Batch Enrollment` e
		JOIN `tabBatch Course` c ON c.parent=e.batch AND c.parenttype='LMS Batch'
		WHERE e.member=%s AND c.course=%s LIMIT 2""",
		(doc.member, doc.course),
	)
	if len(batches) == 1:
		doc.biqat_batch = batches[0][0]


def protect_submission(doc, method=None):
	old = doc.get_doc_before_save()
	if not old:
		return
	if (
		old.biqat_batch != doc.biqat_batch
		or old.member != doc.member
		or old.course != doc.course
		or old.get("assignment") != doc.get("assignment")
		or old.get("quiz") != doc.get("quiz")
	):
		frappe.throw(_("The submitted learner, course and group cannot be reassigned."))
	if doc.doctype != "LMS Assignment Submission":
		return
	for field in ("biqat_graded_by", "biqat_attributed_instructor"):
		doc.set(field, old.get(field))
	if any(old.get(k) != doc.get(k) for k in ("status", "comments", "evaluator")):
		if doc.member == frappe.session.user or not academic(frappe.session.user):
			frappe.throw(_("Ask an authorized reviewer to use Grading."), frappe.PermissionError)


# Native submission views are limited to own records or academic staff.
# Teaching assignments grant access only via the scoped Grading API.
def submission_permission(doc, user=None, ptype=None):
	user = user or frappe.session.user
	if ptype == "create" or academic(user):
		return None
	if doc.member != user or ptype in {"share", "delete"}:
		return False


def submission_query(user, doctype):
	user = user or frappe.session.user
	if not academic(user):
		return f"`tab{doctype}`.member = {frappe.db.escape(user)}"


def quiz_query(user=None):
	return submission_query(user, "LMS Quiz Submission")


def assignment_query(user=None):
	return submission_query(user, "LMS Assignment Submission")


def payment_query(user=None):
	user = user or frappe.session.user
	if user != "Administrator" and "System Manager" not in frappe.get_roles(user):
		return f"`tabLMS Payment`.member = {frappe.db.escape(user)}"


def payment_permission(doc, user=None, ptype=None):
	user = user or frappe.session.user
	if user != "Administrator" and "System Manager" not in frappe.get_roles(user):
		if doc.member != user or ptype not in ("read", "select"):
			return False


def course_permission(doc, user=None, ptype=None):
	user = user or frappe.session.user
	if ptype in {"write", "delete", "share", "submit", "cancel"} and not academic(user):
		if not frappe.db.exists(
			"Course Instructor",
			{
				"parenttype": "LMS Course",
				"parent": doc.name,
				"instructor": user,
			},
		):
			return False


@frappe.whitelist(methods=["POST"])
def save_role(user: str, role: str, value: int):
	from lms.lms.api import save_role as native_save_role

	if (
		role != "LMS Student"
		and frappe.session.user != "Administrator"
		and "System Manager" not in frappe.get_roles()
	):
		frappe.throw(_("Ask an administrator to change staff roles."), frappe.PermissionError)
	return native_save_role(user, role, value)

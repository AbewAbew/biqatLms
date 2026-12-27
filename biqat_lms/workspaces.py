"""Role-aware Home views. A workspace preference is never an authorization grant."""

import frappe
from frappe import _
from frappe.utils import cint, now_datetime
from biqat_lms.teaching import editor

from biqat_lms.access import FINANCE, academic, administrator, assignments
from biqat_lms.grading import get_pending_count, pending_count


def workspace_options(user):
	roles = set(frappe.get_roles(user))
	admin = user == "Administrator" or "System Manager" in roles
	options = []
	if admin:
		options.append("Administration")
	if admin or "Moderator" in roles:
		options.append("Academic")
	if (
		admin
		or roles.intersection({"Course Creator", "Batch Evaluator"})
		or assignments(user)
		or frappe.db.exists("Course Instructor", {"parenttype": ["in", ["LMS Course", "LMS Batch"]], "instructor": user})
	):
		options.append("Teaching")
	if admin or FINANCE in roles:
		options.append("Finance")
	return options or ["Learning"]


def require_finance():
	user = frappe.session.user
	if user == "Guest" or (
		user != "Administrator" and not {FINANCE, "System Manager"}.intersection(frappe.get_roles(user))
	):
		frappe.throw(_("Finance access required."), frappe.PermissionError)


def teaching(user):
	from lms.lms.utils import get_course_card_details
	from biqat_lms.api import get_course_experts_map

	grants = assignments(user)
	editors = frappe.get_all(
		"Course Instructor",
		filters={
			"parenttype": "LMS Course",
			"instructor": user,
		},
		pluck="parent",
	)
	courses = set(editors) | {r.course for r in grants}
	rows = (
		frappe.get_all(
			"LMS Course",
			filters={} if administrator(user) else {"name": ["in", sorted(courses)]},
			fields=[
				"name", "title", "status", "published", "biqat_changes_requested",
				"image", "card_gradient", "short_introduction", "lessons", "enrollments",
				"featured", "rating", "paid_course", "course_price", "currency", "amount_usd",
				"paid_certificate", "enable_certification",
			],
			order_by="title",
		)
		if courses or administrator(user)
		else []
	)
	counts = get_pending_count() if grants or administrator(user) else None
	experts = get_course_experts_map([row.name for row in rows])
	for row in get_course_card_details(rows):
		row.instructors = experts.get(row.name) or row.instructors
		if counts and (administrator(user) or any(r.course == row.name for r in grants)):
			row.pending = counts["by_course"].get(row.name, 0)
		row.editor = administrator(user) or row.name in editors
		row.groups = [r.batch or _("All groups") for r in grants if r.course == row.name]
	batches = {r.batch for r in grants if r.batch}
	batches.update(
		frappe.get_all(
			"Course Instructor",
			filters={
				"parenttype": "LMS Batch",
				"instructor": user,
			},
			pluck="parent",
		)
	)
	classes = (
		frappe.get_all(
			"LMS Live Class",
			filters={
				"batch_name": ["in", sorted(batches)],
				"date": [">=", frappe.utils.today()],
			},
			fields=["batch_name", "title", "date", "time", "timezone"],
			order_by="date, time",
			limit_page_length=5,
		)
		if batches
		else []
	)
	return {
		"courses": rows,
		"can_create": administrator(user) or "Course Creator" in frappe.get_roles(user),
		"classes": classes,
		"pending": counts["count"] if counts else None,
	}


def get_workspace(name, user):
	if name == "Teaching":
		return teaching(user)
	if name == "Finance":
		return payments()
	if name == "Academic":
		counts = pending_count(frappe._dict(kind="staff", user=user))
		return {
			"pending": counts["count"],
			"outstanding": [
				{"course": course, "title": frappe.db.get_value("LMS Course", course, "title"),
				 "count": count, "teachers": frappe.get_all("Biqat Teaching Assignment",
				 filters={"enabled": 1, "course": course}, pluck="teacher")}
				for course, count in counts["by_course"].items()
			],
			"batches": frappe.db.count("LMS Batch", {"published": 1}),
			"reviews": frappe.get_all(
				"LMS Course",
				filters={"published": 0, "status": "Under Review"},
				fields=["name", "title"],
				order_by="modified",
			),
		}
	if name == "Administration":
		return {
			"users": frappe.db.count("User", {"enabled": 1, "name": ["not in", ["Administrator", "Guest"]]}),
			"courses": frappe.db.count("LMS Course"),
			"assignments": frappe.db.count("Biqat Teaching Assignment", {"enabled": 1}),
			"payments": frappe.db.count("LMS Payment"),
		}
	frappe.throw(_("Unknown workspace."))


@frappe.whitelist()
def payments(start=0, state="all"):
	require_finance()
	filters = {}
	if state == "pending":
		filters["payment_received"] = 0
	elif state == "received":
		filters["payment_received"] = 1
	elif state != "all":
		frappe.throw(_("Invalid payment filter."))
	rows = frappe.get_all(
		"LMS Payment",
		filters=filters,
		fields=[
			"name",
			"creation",
			"member",
			"amount",
			"currency",
			"payment_received",
			"payment_id",
			"payment_for_document",
			"payment_for_document_type",
			"payment_for_certificate",
			"biqat_checked_by",
			"biqat_checked_on",
		],
		order_by="creation desc, name desc",
		limit_start=max(cint(start), 0),
		limit_page_length=20,
	)
	for row in rows:
		row.own = row.member == frappe.session.user
		if row.payment_for_document_type in ("LMS Course", "LMS Batch") and not row.payment_for_certificate:
			batch = row.payment_for_document_type == "LMS Batch"
			row.enrolled = bool(
				frappe.db.exists(
					"LMS Batch Enrollment" if batch else "LMS Enrollment",
					{"member": row.member, "batch" if batch else "course": row.payment_for_document},
				)
			)
	return {
		"rows": rows,
		"total": frappe.db.count("LMS Payment", filters),
		"received": frappe.db.count("LMS Payment", {"payment_received": 1}),
		"pending": frappe.db.count("LMS Payment", {"payment_received": 0}),
	}


@frappe.whitelist(methods=["POST"])
def reconcile(payment: str):
	"""Record a finance officer's independent check without modifying entitlement or payment state."""
	require_finance()
	row = frappe.db.get_value(
		"LMS Payment",
		payment,
		["member", "payment_received", "biqat_checked_by"],
		as_dict=True,
		for_update=True,
	)
	if not row or row.member == frappe.session.user or not row.payment_received:
		frappe.throw(_("Choose a received payment from another account."), frappe.PermissionError)
	if row.biqat_checked_by:
		frappe.throw(_("This payment was already checked."))
	frappe.db.set_value(
		"LMS Payment",
		payment,
		{
			"biqat_checked_by": frappe.session.user,
			"biqat_checked_on": now_datetime(),
		},
	)


def guard_publication(doc, method=None):
	if doc.flags.biqat_review or administrator(frappe.session.user):
		return
	old = doc.get_doc_before_save()
	if cint(doc.published) != cint(old.published if old else 0):
		frappe.throw(_("Only an academic moderator can publish or unpublish."), frappe.PermissionError)
	if not doc.published and doc.status == "Approved":
		frappe.throw(_("Submit the course for academic review."), frappe.PermissionError)


@frappe.whitelist(methods=["POST"])
def review_course(course: str, action: str):
	if action == "submit":
		if not editor(course, frappe.session.user):
			frappe.throw(_("Course editor required."), frappe.PermissionError)
	elif action not in ("return", "publish") or not academic(frappe.session.user):
		frappe.throw(_("Academic reviewer required."), frappe.PermissionError)
	doc = frappe.get_doc("LMS Course", course, for_update=True)
	if doc.published or (action != "submit" and doc.status != "Under Review"):
		frappe.throw(_("This course is no longer awaiting this action."))
	doc.flags.biqat_review = True
	doc.biqat_changes_requested = int(action == "return")
	doc.status = "Under Review" if action == "submit" else "In Progress"
	doc.published = int(action == "publish")
	doc.save(ignore_permissions=True)


@frappe.whitelist()
def my_feedback():
	user = frappe.session.user
	if user == "Guest":
		frappe.throw(_("Sign in first."), frappe.PermissionError)
	return frappe.db.sql(
		"""SELECT assignment_title AS title, status, comments AS feedback, creation AS submitted
		FROM `tabLMS Assignment Submission` WHERE member=%s
		UNION ALL
		SELECT q.quiz_title, IF(r.biqat_graded, CONCAT(r.marks,' / ',r.marks_out_of),'Awaiting review'),
			IF(r.biqat_graded,r.biqat_feedback,NULL), q.creation
		FROM `tabLMS Quiz Submission` q
		JOIN `tabLMS Quiz Result` r ON r.parent=q.name AND r.parenttype='LMS Quiz Submission'
		JOIN `tabLMS Question` item ON item.name=r.question_name AND item.type='Open Ended'
		WHERE q.member=%s ORDER BY submitted DESC LIMIT 50""",
		(user, user),
		as_dict=True,
	)

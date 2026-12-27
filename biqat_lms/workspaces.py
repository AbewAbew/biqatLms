"""Role-aware Home views. A workspace preference is never an authorization grant."""

import frappe
from frappe import _
from frappe.utils import cint, now_datetime
from biqat_lms.teaching import editor

from biqat_lms.access import FINANCE, academic, administrator, assignments
from biqat_lms.grading import get_pending_count, pending_groups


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


def grading_oversight(user):
	"""Match the original submission group to active graders without exposing student work."""
	groups = pending_groups(frappe._dict(kind="staff", user=user))
	if not groups:
		return []
	courses = {r.course for r in groups if r.course}
	titles = dict(frappe.get_all("LMS Course", filters={"name": ["in", list(courses)]},
		fields=["name", "title"], as_list=True)) if courses else {}
	batches = {r.batch for r in groups if r.batch}
	batch_titles = dict(frappe.get_all("LMS Batch", filters={"name": ["in", list(batches)]},
		fields=["name", "title"], as_list=True)) if batches else {}
	teachers = {}
	for grant in frappe.db.sql("""
		SELECT a.course, a.batch, u.full_name, a.teacher
		FROM `tabBiqat Teaching Assignment` a
		JOIN `tabUser` u ON u.name=a.teacher AND u.enabled=1
		JOIN `tabBiqat Instructor Profile` p ON p.name=a.profile AND p.enabled=1
		WHERE a.enabled=1 AND (IFNULL(a.batch,'')='' OR EXISTS (
			SELECT 1 FROM `tabBatch Course` bc WHERE bc.parent=a.batch
			AND bc.parenttype='LMS Batch' AND bc.course=a.course))
		ORDER BY u.full_name, a.teacher""", as_dict=True):
		teachers.setdefault((grant.course, grant.batch or ""), []).append(grant.full_name or grant.teacher)
	return [
		{
			"course": r.course,
			"title": titles.get(r.course) or r.course or _("Unlinked submission"),
			"batch": batch_titles.get(r.batch, r.batch),
			"count": int(r.items_pending),
			"oldest": r.oldest,
			"teachers": teachers.get((r.course, ""), []) + (
				teachers.get((r.course, r.batch), []) if r.batch else []
			),
		}
		for r in groups
	]


def _course_reviews():
	"""Use the same instructor credits as the course catalogue."""
	from biqat_lms.api import get_course_experts_map

	rows = frappe.get_all(
		"LMS Course",
		filters={"published": 0, "status": "Under Review"},
		fields=["name", "title", "biqat_review_submitted_at as submitted_at"],
		order_by="biqat_review_submitted_at asc, name asc",
	)
	if not rows:
		return []
	names = [row.name for row in rows]
	credits = get_course_experts_map(names)
	editors = {}
	for row in frappe.db.sql("""
		SELECT i.parent, u.full_name
		FROM `tabCourse Instructor` i JOIN `tabUser` u ON u.name=i.instructor
		WHERE i.parenttype='LMS Course' AND i.parent IN %(courses)s
		AND i.instructor != 'Administrator' ORDER BY i.idx
	""", {"courses": tuple(names)}, as_dict=True):
		editors.setdefault(row.parent, []).append(row.full_name)
	for row in rows:
		row.instructors = [profile.full_name for profile in credits.get(row.name, [])] or editors.get(row.name, [])
	return rows


def get_workspace(name, user):
	if name == "Teaching":
		return teaching(user)
	if name == "Finance":
		return {
			**payments(),
			"courses": frappe.db.sql("""
				SELECT DISTINCT p.payment_for_document AS value, COALESCE(c.title, p.payment_for_document) AS label
				FROM `tabLMS Payment` p LEFT JOIN `tabLMS Course` c ON c.name=p.payment_for_document
				WHERE p.payment_for_document_type='LMS Course' AND p.payment_for_document IS NOT NULL
				ORDER BY label""", as_dict=True),
		}
	if name == "Academic":
		today = frappe.utils.today()
		outstanding = grading_oversight(user)
		return {
			"pending": sum(row["count"] for row in outstanding),
			"outstanding": outstanding,
			"published_courses": frappe.db.count("LMS Course", {"published": 1}),
			"batches": frappe.db.count("LMS Batch", {
				"published": 1, "start_date": ["<=", today], "end_date": [">=", today],
			}),
			"reviews": _course_reviews(),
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
def payments(start: int = 0, state: str = "all", search: str = "", course: str = "",
             from_date: str = "", to_date: str = ""):
	"""Summarize the full filtered ledger. Keep currencies and enrollment types separate."""
	from frappe.utils import add_days, getdate

	require_finance()
	conditions = ["1=1"]
	args = {"offset": max(cint(start), 0)}
	if state in ("pending", "received"):
		conditions.append("p.payment_received = %(received)s")
		args["received"] = int(state == "received")
	elif state != "all":
		frappe.throw(_("Invalid payment filter."))
	if course:
		conditions.append("p.payment_for_document_type='LMS Course' AND p.payment_for_document=%(course)s")
		args["course"] = course
	if search.strip():
		conditions.append("""LOCATE(LOWER(%(term)s), LOWER(CONCAT_WS(' ', u.full_name,
			p.member, p.name, p.order_id, p.payment_id, p.billing_name))) > 0""")
		args["term"] = search.strip()
	if from_date and to_date and getdate(from_date) > getdate(to_date):
		frappe.throw(_("Start date must be on or before end date."))
	if from_date:
		conditions.append("p.creation >= %(from_date)s")
		args["from_date"] = getdate(from_date)
	if to_date:
		conditions.append("p.creation < %(until)s")
		args["until"] = add_days(getdate(to_date), 1)

	# Existence checks avoid duplicating payment amounts when several records match.
	enrollment = """CASE
		WHEN p.payment_for_certificate=1 THEN NULL
		WHEN p.payment_for_document_type='LMS Course' THEN EXISTS (
			SELECT 1 FROM `tabLMS Enrollment` e
			WHERE e.course=p.payment_for_document AND e.member=p.member)
		WHEN p.payment_for_document_type='LMS Batch' THEN EXISTS (
			SELECT 1 FROM `tabLMS Batch Enrollment` e
			WHERE e.batch=p.payment_for_document AND e.member=p.member)
		END"""
	source = f"""FROM `tabLMS Payment` p
		LEFT JOIN `tabUser` u ON u.name=p.member
		WHERE {' AND '.join(conditions)}"""
	totals = frappe.db.sql(f"""
		SELECT p.currency, COUNT(*) AS total,
			SUM(CASE WHEN p.payment_received=1 THEN p.amount ELSE 0 END) AS amount,
			SUM(p.payment_received=1) AS received,
			SUM(p.payment_received=0) AS pending,
			SUM(p.payment_received=1 AND COALESCE(p.biqat_checked_by,'')='') AS unreconciled,
			SUM(CASE WHEN p.payment_received=1 AND ({enrollment})=0 THEN 1 ELSE 0 END) AS issues
		{source} GROUP BY p.currency ORDER BY p.currency""", args, as_dict=True)
	method = "p.payment_method" if frappe.get_meta("LMS Payment").has_field("payment_method") else "NULL"
	rows = frappe.db.sql(f"""
		SELECT p.name, p.creation, p.member, COALESCE(NULLIF(u.full_name,''),p.billing_name) AS student,
			p.amount, p.currency, p.payment_received, p.payment_id, p.order_id, p.source,
			p.payment_for_document, p.payment_for_document_type, p.payment_for_certificate,
			p.biqat_checked_by, p.biqat_checked_on, {method} AS payment_method,
			{enrollment} AS enrolled
		{source} ORDER BY p.creation DESC, p.name DESC LIMIT 20 OFFSET %(offset)s""", args, as_dict=True)
	for doctype in ("LMS Course", "LMS Batch"):
		items = [r for r in rows if r.payment_for_document_type == doctype]
		if items:
			titles = dict(frappe.get_all(doctype, filters={"name": ["in", [r.payment_for_document for r in items]]},
				fields=["name", "title"], as_list=True))
			for row in items:
				row.title = titles.get(row.payment_for_document) or row.payment_for_document
	for row in rows:
		row.own = row.member == frappe.session.user
		if row.enrolled is not None:
			row.enrolled = bool(row.enrolled)
	return {
		"rows": rows,
		"amounts": [{"currency": t.currency, "amount": t.amount} for t in totals if t.received],
		**{key: sum(cint(t[key]) for t in totals)
			for key in ("total", "received", "pending", "unreconciled", "issues")},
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
	old = doc.get_doc_before_save()
	# Only the transition into review records a submission. Ignore stale form values.
	if doc.status == "Under Review" and (not old or old.status != "Under Review"):
		doc.biqat_review_submitted_at = now_datetime()
	else:
		doc.biqat_review_submitted_at = old.biqat_review_submitted_at if old else None
	if doc.flags.biqat_review or administrator(frappe.session.user):
		return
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

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

INSTRUCTOR_PROFILE_LINK = "Biqat Instructor Profile"

# All Biqat-owned columns on upstream doctypes are prefixed so a future Frappe
# Learning release can add its own `graded`/`feedback` fields without colliding.
BATCH_FIELD = {
	"fieldname": "biqat_batch",
	"label": "Teaching batch at submission",
	"fieldtype": "Link",
	"options": "LMS Batch",
	"read_only": 1,
	"insert_after": "course",
}
GRADING_CUSTOM_FIELDS = {
	"LMS Course": [{
		"fieldname": "biqat_changes_requested",
		"label": "Changes requested",
		"fieldtype": "Check",
		"read_only": 1,
		"hidden": 1,
		"no_copy": 1,
		"insert_after": "status",
	}, {
		"fieldname": "biqat_review_submitted_at",
		"label": "Submitted for review at",
		"fieldtype": "Datetime",
		"read_only": 1,
		"hidden": 1,
		"no_copy": 1,
		"insert_after": "biqat_changes_requested",
	}],
	"LMS Payment": [
		{
			"fieldname": "biqat_checked_by",
			"label": "Reconciled by",
			"fieldtype": "Link",
			"options": "User",
			"read_only": 1,
			"no_copy": 1,
			"insert_after": "payment_received",
		},
		{
			"fieldname": "biqat_checked_on",
			"label": "Reconciled on",
			"fieldtype": "Datetime",
			"read_only": 1,
			"no_copy": 1,
			"insert_after": "biqat_checked_by",
		},
	],
	"LMS Quiz Submission": [BATCH_FIELD.copy()],
	"LMS Assignment Submission": [
		BATCH_FIELD.copy(),
		{
			"fieldname": "biqat_attributed_instructor",
			"label": "Attributed Instructor",
			"fieldtype": "Link",
			"options": INSTRUCTOR_PROFILE_LINK,
			"description": "Managed instructor whose judgement this grade represents. Shown to the learner.",
			"insert_after": "evaluator",
		},
		{
			"fieldname": "biqat_graded_by",
			"label": "Graded By (Internal)",
			"fieldtype": "Link",
			"options": "User",
			"description": "Account that recorded the grade. Internal audit trail, never shown to the learner.",
			"insert_after": "biqat_attributed_instructor",
			"read_only": 1,
		},
	],
	"LMS Quiz Result": [
		{
			"fieldname": "biqat_graded",
			"label": "Graded",
			"fieldtype": "Check",
			"description": "Set once a human has reviewed this answer. Distinguishes a deliberate zero from an unreviewed answer.",
			"insert_after": "marks_out_of",
		},
		{
			"fieldname": "biqat_feedback",
			"label": "Feedback",
			"fieldtype": "Small Text",
			"insert_after": "biqat_graded",
		},
		{
			"fieldname": "biqat_attributed_instructor",
			"label": "Attributed Instructor",
			"fieldtype": "Link",
			"options": INSTRUCTOR_PROFILE_LINK,
			"insert_after": "biqat_feedback",
		},
		{
			"fieldname": "biqat_graded_by",
			"label": "Graded By (Internal)",
			"fieldtype": "Link",
			"options": "User",
			"insert_after": "biqat_attributed_instructor",
			"read_only": 1,
		},
	],
}


def create_grading_custom_fields():
	"""Add the Biqat grading columns to the upstream submission doctypes."""
	create_custom_fields(GRADING_CUSTOM_FIELDS, ignore_validate=True)
	frappe.clear_cache()

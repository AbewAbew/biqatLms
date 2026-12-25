import frappe
from frappe import _
from frappe.model.document import Document


class BiqatTeachingAssignment(Document):
	def validate(self):
		if not self.enabled:
			return
		if self.teacher in {"Guest", "Administrator"} or not frappe.db.get_value(
			"User", self.teacher, "enabled"
		):
			frappe.throw(_("Choose an enabled personal account."))
		if not frappe.db.get_value("Biqat Instructor Profile", self.profile, "enabled"):
			frappe.throw(_("Choose an enabled instructor profile."))
		if self.batch and not frappe.db.exists(
			"Batch Course", {"parent": self.batch, "parenttype": "LMS Batch", "course": self.course}
		):
			frappe.throw(_("The selected batch does not include this course."))
		rows = frappe.get_all(
			self.doctype,
			filters={"teacher": self.teacher, "enabled": 1},
			fields=["name", "profile", "course", "batch"],
		)
		for row in rows:
			if row.name == self.name:
				continue
			if row.profile != self.profile:
				frappe.throw(_("Use the same instructor profile for this account."))
			if row.course == self.course and (not self.batch or not row.batch or row.batch == self.batch):
				frappe.throw(_("This overlaps another active teaching assignment."))

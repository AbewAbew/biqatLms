"""Biqat staff and learner boundaries. Keep Frappe's own OAuth state and password flows."""

import frappe
from frappe import _
from frappe.utils import cint

from biqat_lms.access import ASSIGNMENT, FINANCE, administrator

STAFF = {"System Manager", "Moderator", "Course Creator", "Batch Evaluator", FINANCE}
STUDENT = "LMS Student"


def biqat_separate_login():
	return bool(cint(frappe.conf.get("biqat_separate_login")))


def teaching_link(user):
	return frappe.db.exists(ASSIGNMENT, {"teacher": user, "enabled": 1}) or frappe.db.exists(
		"Course Instructor", {"instructor": user, "parenttype": ["in", ["LMS Course", "LMS Batch"]]}
	)


def is_staff(user):
	if not user or user == "Guest":
		return False
	if user == "Administrator":
		return True
	# During password authentication the request may not yet have a session.
	return bool(frappe.db.exists("Has Role", {
		"parenttype": "User", "parent": user, "role": ["in", list(STAFF)],
	}) or teaching_link(user))


def has_learning_history(user):
	return any(
		frappe.db.exists(doctype, {"member": user})
		for doctype in (
			"LMS Enrollment", "LMS Batch Enrollment", "LMS Assignment Submission",
			"LMS Quiz Submission", "LMS Payment", "LMS Certificate",
		)
	)


def review_accounts():
	"""Bench only. Inventory before rollout, without migrating or deleting records."""
	result = []
	for user in frappe.get_all("User", filters={"enabled": 1}, pluck="name"):
		if is_staff(user):
			result.append({
				"user": user,
				"learning_history": has_learning_history(user),
				"google_link": bool(frappe.get_doc("User", user).get_social_login_userid("google")),
			})
	return result


def validate_user(doc, method=None):
	if doc.name in {"Guest", "Administrator"} or frappe.flags.in_install:
		return
	roles = {r.role for r in doc.roles}
	old = doc.get_doc_before_save()
	previous = {r.role for r in old.roles} if old else set()
	linked = old and teaching_link(doc.name)
	if not roles.intersection(STAFF) and not linked:
		if biqat_separate_login() and old and STUDENT not in previous and STUDENT in roles:
			frappe.throw(_("Use a separate Google account for learning."))
		return
	if old and not previous.intersection(STAFF) and not linked:
		if (biqat_separate_login() and STUDENT in previous) or doc.get_social_login_userid("google") or has_learning_history(doc.name):
			frappe.throw(_("This email is already used for learning. Invite staff with another email."))
	if STUDENT in roles:
		if doc.role_profile_name or (old and STUDENT not in previous):
			frappe.throw(_("Use a different email for student access."))
		# LMS adds this row in User.before_insert even for an invited staff account.
		doc.set("roles", [r for r in doc.roles if r.role != STUDENT])


def check_login(login_manager):
	if not biqat_separate_login() or login_manager.user == "Guest" or not getattr(frappe.local, "request", None):
		return
	staff = is_staff(login_manager.user)
	if frappe.flags.biqat_google_login:
		if staff:
			frappe.throw(_("Use staff sign-in or choose a different Google account."), frappe.AuthenticationError)
	elif not staff:
		frappe.throw(_("Students sign in with Google. Choose Continue with Google."), frappe.AuthenticationError)
	elif "oauth2_logins." in (frappe.form_dict.get("cmd") or ""):
		frappe.throw(_("Staff must sign in with email and password."), frappe.AuthenticationError)


@frappe.whitelist(allow_guest=True)
def google_login(code: str, state: str):
	from frappe.integrations.oauth2_logins import decoder_compat, login_via_google
	from frappe.utils import oauth

	if not biqat_separate_login():
		return login_via_google(code, state)
	info = oauth.get_info_via_oauth("google", code, decoder_compat)
	email = (oauth.get_email(info) or "").strip().lower()
	if not email or not (info.get("email_verified") is True or info.get("verified_email") is True):
		frappe.throw(_("Choose a verified Google account."), frappe.AuthenticationError)
	# Check before Frappe attaches the social identity to an existing User.
	if frappe.db.exists("User", email) and (is_staff(email) or STUDENT not in frappe.get_roles(email)):
		if oauth.consume_oauth_state(state) is None:
			frappe.throw(_("Login expired. Please try again."), frappe.AuthenticationError)
		frappe.local.flags.redirect_location = "/login?biqat_staff_email=1"
		raise frappe.Redirect
	frappe.flags.biqat_google_login = True
	return oauth.login_oauth_user(info, provider="google", state=state)


def check_request():
	from biqat_lms.teaching import check_editor_action

	cmd = frappe.form_dict.get("cmd") or frappe.request.path.partition("/method/")[2].split("/")[0]
	check_editor_action(cmd)
	if not biqat_separate_login():
		return
	if cmd.startswith("frappe.integrations.oauth2_logins.") and cmd != "frappe.integrations.oauth2_logins.login_via_google":
		frappe.throw(_("Use Google for learning or staff sign-in."), frappe.PermissionError)
	if cmd in {
		"lms.lms.user.sign_up", "frappe.core.doctype.user.user.sign_up",
		"frappe.www.login.send_login_link", "frappe.www.login.login_via_key",
	}:
		frappe.throw(_("Students register with Google. Staff receive an invitation."), frappe.PermissionError)


def learner_record(doc, method=None):
	if method != "on_trash" and doc.member and is_staff(doc.member):
		frappe.throw(_("Use a separate student account for learning."), frappe.PermissionError)
	if doc.doctype in {"LMS Enrollment", "LMS Batch Enrollment"}:
		user = frappe.session.user
		if method == "on_trash" or user != doc.member:
			if not administrator(user):
				frappe.throw(_("Only administrators can manage enrollment."), frappe.PermissionError)


def admin_write(doc, user=None, ptype=None):
	if ptype not in ("read", "select", "print", "report") and not administrator(user or frappe.session.user):
		return False


@frappe.whitelist(allow_guest=True)
def user_info():
	from lms.lms.api import get_user_info
	from biqat_lms.workspaces import workspace_options
	from biqat_lms.access import current_grader

	info = get_user_info()
	if info:
		info.biqat_workspaces = workspace_options(info.name)
		info.is_student = info.biqat_workspaces == ["Learning"]
		info.biqat_grader = bool(current_grader())
	return info

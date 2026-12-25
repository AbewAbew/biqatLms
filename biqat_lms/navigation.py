"""Keep the public series page separate from authenticated LMS Home."""

import json
from urllib.parse import urlsplit

import frappe
from lms.lms.utils import get_lms_path, get_lms_route


def website_home(user):
	return get_lms_path() if user and user != "Guest" else "menbere-tsehay"


def new_session(login_manager):
	if login_manager.user and login_manager.user != "Guest":
		frappe.flags.biqat_signed_in = True


def login_destination(request, response):
	"""Frappe chooses default apps *after* the login hooks. Change only successful defaults."""
	if not frappe.flags.biqat_signed_in or response is None:
		return
	if (
		response.status_code == 200
		and response.is_json
		and (frappe.form_dict.get("cmd") == "login" or request.path == "/api/method/login")
	):
		data = response.get_json()
		if data.get("message") in ("Logged In", "No App") and not data.get("redirect_to"):
			data["home_page"] = get_lms_route()
			response.set_data(json.dumps(data))
	elif response.status_code == 302 and request.path.endswith(".login_via_google"):
		location = urlsplit(response.headers.get("Location", ""))
		if (
			location.path.rstrip("/") in {"", "/me", "/apps", "/app", "/menbere-tsehay"}
			and not location.query
		):
			response.headers["Location"] = get_lms_route()

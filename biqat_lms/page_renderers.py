from pathlib import Path

import frappe
from frappe.website.page_renderers.base_renderer import BaseRenderer
from frappe.website.page_renderers.template_page import TemplatePage
from lms.lms.utils import get_lms_route

THEME_SCRIPT = '<script src="/assets/biqat_lms/js/theme.js?v=1"></script>'
CUSTOMIZATION_SCRIPT = '<script src="/assets/biqat_lms/js/lms_customizations.js?v=39"></script>'
WORKSPACES = (
	'<link rel="stylesheet" href="/assets/biqat_lms/css/workspaces.css?v=2">'
	'<script src="/assets/biqat_lms/js/workspaces.js?v=2"></script>'
)
COURSE_LANGUAGE_SCRIPT = '<script src="/assets/biqat_lms/js/course_languages.js?v=3"></script>'


class MemberPage(TemplatePage):
	"""Use the Biqat Vue build with the stock LMS boot, metadata and CSRF handling."""

	def update_context(self):
		super().update_context()
		# This timestamp changes on login. Never expose the session ID to JavaScript.
		self.context.boot["biqat_login"] = frappe.session.data.get("creation")

	def get_raw_template(self):
		entry = Path(__file__).parent / "public/frontend/index.html"
		return entry.read_text() if entry.is_file() else super().get_raw_template()


class BiqatLMSRenderer(BaseRenderer):
	"""Render the stock LMS application with Biqat's small UI extension loaded."""

	def can_render(self):
		return self.path == "_lms" or (self.path == "menbere-tsehay" and frappe.session.user != "Guest")

	def render(self):
		# Vue needs the real LMS base URL, even for a cached landing-page redirect.
		if self.path == "menbere-tsehay" or (
			frappe.session.user != "Guest" and frappe.request.path.strip("/") in {"", "index", "index.html"}
		):
			frappe.flags.redirect_location = get_lms_route()
			raise frappe.Redirect(302)
		response = MemberPage(self.path, self.http_status_code).render()
		html = response.get_data(as_text=True)
		response.set_data(inject_customization_script(html))
		return response


def inject_customization_script(html: str) -> str:
	if CUSTOMIZATION_SCRIPT in html:
		return html
	return html.replace(
		"<head>",
		f"<head>\n\t{THEME_SCRIPT}\n\t{CUSTOMIZATION_SCRIPT}\n\t{WORKSPACES}\n\t{COURSE_LANGUAGE_SCRIPT}",
		1,
	)

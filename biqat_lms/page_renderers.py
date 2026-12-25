from frappe.website.page_renderers.base_renderer import BaseRenderer
from frappe.website.page_renderers.template_page import TemplatePage

THEME_SCRIPT = '<script src="/assets/biqat_lms/js/theme.js?v=1"></script>'
CUSTOMIZATION_SCRIPT = '<script src="/assets/biqat_lms/js/lms_customizations.js?v=38"></script>'
WORKSPACES = (
	'<link rel="stylesheet" href="/assets/biqat_lms/css/workspaces.css?v=1">'
	'<script src="/assets/biqat_lms/js/workspaces.js?v=1"></script>'
)
COURSE_LANGUAGE_SCRIPT = '<script src="/assets/biqat_lms/js/course_languages.js?v=3"></script>'


class BiqatLMSRenderer(BaseRenderer):
	"""Render the stock LMS application with Biqat's small UI extension loaded."""

	def can_render(self):
		return self.path == "_lms"

	def render(self):
		response = TemplatePage(self.path, self.http_status_code).render()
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

app_name = "biqat_lms"
app_title = "Biqat Learning"
app_publisher = "Biqat"
app_description = "Customizations and integrations for the Biqat learning platform"
app_email = "abenezerberbatov@gmail.com"
app_license = "agpl-3.0"

# Apps
# ------------------

required_apps = ["frappe/lms"]

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "biqat_lms",
# 		"logo": "/assets/biqat_lms/logo.png",
# 		"title": "Biqat Learning",
# 		"route": "/biqat_lms",
# 		"has_permission": "biqat_lms.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/biqat_lms/css/biqat_lms.css"
# app_include_js = "/assets/biqat_lms/js/biqat_lms.js"

# include js, css files in header of web template
# web_include_css = "/assets/biqat_lms/css/biqat_lms.css"
# web_include_js = "/assets/biqat_lms/js/biqat_lms.js"

# Initialize the website theme in <head>, including native authentication pages.
base_template = "templates/biqat_base.html"
jinja = {"methods": ["biqat_lms.accounts.biqat_separate_login"]}

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "biqat_lms/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "biqat_lms/public/icons.svg"

# Home Pages
# ----------

# Frappe OAuth sends website users to /me when no redirect was supplied.
website_redirects = [{"source": "/me", "target": "/lms"}]

# Public visitors see the series. Signed-in members start on their LMS Home.
get_website_user_home_page = "biqat_lms.navigation.website_home"
on_login = "biqat_lms.accounts.check_login"
auth_hooks = ["biqat_lms.accounts.check_request"]
on_session_creation = "biqat_lms.navigation.new_session"
after_request = ["biqat_lms.navigation.login_destination"]
home_page = "menbere-tsehay"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "biqat_lms.utils.jinja_methods",
# 	"filters": "biqat_lms.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "biqat_lms.install.before_install"
after_install = [
	"biqat_lms.setup.site_defaults.configure_ethiopian_site_defaults",
	"biqat_lms.setup.grading_fields.create_grading_custom_fields",
	"biqat_lms.access.install_roles",
	"biqat_lms.course_languages.create_course_language_field",
]

# Keep site-level defaults and derived Program counts correct after migrations.
after_migrate = [
	"biqat_lms.course_languages.create_course_language_field",
	"biqat_lms.setup.site_defaults.configure_ethiopian_site_defaults",
	"biqat_lms.setup.programs.sync_program_member_counts",
	"biqat_lms.setup.instructor_profiles.prune_orphaned_instructor_attributions",
	"biqat_lms.setup.grading_fields.create_grading_custom_fields",
	"biqat_lms.access.install_roles",
]

# Uninstallation
# ------------

# before_uninstall = "biqat_lms.uninstall.before_uninstall"
# after_uninstall = "biqat_lms.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "biqat_lms.utils.before_app_install"
# after_app_install = "biqat_lms.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "biqat_lms.utils.before_app_uninstall"
# after_app_uninstall = "biqat_lms.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "biqat_lms.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
	"LMS Live Class": "biqat_lms.overrides.lms_live_class.BiqatLMSLiveClass",
}

# lms.lms.doctype.lms_course.lms_course.send_notification_for_published_courses is
# a plain scheduled job, not a whitelisted method, so override_whitelisted_methods
# can't intercept it. Patch its two branches directly at import time instead, so
# the "course published" broadcast credits the managed instructor rather than the
# internal editor.
from biqat_lms.overrides import lms_course as _lms_course_patch

_lms_course_patch.apply()

# Document Events
# ---------------
# Hook on document methods and events

permission_query_conditions = {
	"LMS Assignment Submission": "biqat_lms.access.assignment_query",
	"LMS Quiz Submission": "biqat_lms.access.quiz_query",
	"LMS Payment": "biqat_lms.access.payment_query",
}

has_permission = {
	"Course Lesson": "biqat_lms.teaching.content_permission",
	"Course Chapter": "biqat_lms.teaching.content_permission",
	"LMS Assignment": "biqat_lms.teaching.content_permission",
	"LMS Quiz": "biqat_lms.teaching.content_permission",
	"LMS Question": "biqat_lms.teaching.content_permission",
	"LMS Settings": "biqat_lms.accounts.admin_write",
	"Biqat Teaching Assignment": "biqat_lms.accounts.admin_write",
	"LMS Course": "biqat_lms.access.course_permission",
	"LMS Assignment Submission": "biqat_lms.access.submission_permission",
	"LMS Quiz Submission": "biqat_lms.access.submission_permission",
	"LMS Payment": "biqat_lms.access.payment_permission",
}

doc_events = {
	"User": {"validate": "biqat_lms.accounts.validate_user"},
	"LMS Enrollment": {"before_insert": "biqat_lms.accounts.learner_record", "on_trash": "biqat_lms.accounts.learner_record"},
	"LMS Batch Enrollment": {"before_insert": "biqat_lms.accounts.learner_record", "on_trash": "biqat_lms.accounts.learner_record"},
	"LMS Payment": {"before_insert": "biqat_lms.accounts.learner_record"},
	"LMS Course": {
		"before_validate": "biqat_lms.teaching.prepare_course",
		"validate": "biqat_lms.workspaces.guard_publication",
		"after_insert": "biqat_lms.teaching.assign_creator",
	},
	"Chapa Settings": {
		"on_update": "biqat_lms.setup.payment_defaults.create_chapa_gateway",
	},
	"LMS Batch": {
		"before_validate": "biqat_lms.api.ensure_internal_batch_manager",
	},
	"LMS Settings": {
		"validate": "biqat_lms.setup.payment_defaults.validate_payment_configuration",
	},
	"LMS Assignment Submission": {
		"before_insert": "biqat_lms.access.capture_batch",
		"validate": "biqat_lms.access.protect_submission",
		"after_insert": "biqat_lms.grading.notify_instructor_of_assignment",
	},
	"LMS Quiz Submission": {
		"before_insert": "biqat_lms.access.capture_batch",
		"validate": "biqat_lms.access.protect_submission",
		"after_insert": "biqat_lms.grading.notify_instructor_of_quiz",
	},
}

# Keep the stock payment integrations installed, but expose only the gateways
# selected for the Biqat LMS administrator interface.
override_whitelisted_methods = {
	"lms.lms.api.get_user_info": "biqat_lms.accounts.user_info",
	"frappe.integrations.oauth2_logins.login_via_google": "biqat_lms.accounts.google_login",
	"lms.lms.api.save_role": "biqat_lms.members.save_role",
	"lms.lms.api.get_members": "biqat_lms.members.get_members",
	"lms.lms.utils.get_roles": "biqat_lms.members.get_roles",
	"frappe.client.get_list": "biqat_lms.api.get_list",
	# The LMS bundle targets a newer Frappe than the pinned one; without this the
	# missing endpoint logs a traceback in the console on every page load.
	"frappe.utils.telemetry.pulse.client.boot_config": "biqat_lms.api.telemetry_boot_config",
	"lms.lms.api.get_created_courses": "biqat_lms.api.get_created_courses",
	"lms.lms.api.get_created_batches": "biqat_lms.api.get_created_batches",
	"lms.lms.api.get_my_batches": "biqat_lms.api.get_my_batches",
	"lms.lms.api.get_my_courses": "biqat_lms.api.get_my_courses",
	"lms.lms.api.get_admin_live_classes": "biqat_lms.api.get_admin_live_classes",
	"lms.lms.api.get_my_live_classes": "biqat_lms.api.get_my_live_classes",
	"lms.lms.api.get_profile_details": "biqat_lms.api.get_profile_details",
	# Platform statistics are staff-only: upstream serves every one of these to
	# guests with no role check, and the sidebar entry has no visibility rule.
	"lms.lms.api.get_sidebar_settings": "biqat_lms.api.get_sidebar_settings",
	"lms.lms.api.get_chart_details": "biqat_lms.api.get_chart_details",
	"lms.lms.utils.get_chart_data": "biqat_lms.api.get_chart_data",
	"lms.lms.utils.get_course_completion_data": "biqat_lms.api.get_course_completion_data",
	"lms.lms.doctype.lms_batch.lms_batch.create_google_meet_live_class": "biqat_lms.api.create_google_meet_live_class",
	"lms.lms.utils.get_course_details": "biqat_lms.api.get_course_details",
	"lms.lms.utils.get_courses": "biqat_lms.api.get_courses",
	"lms.lms.utils.get_batch_details": "biqat_lms.api.get_batch_details",
	"lms.lms.utils.get_batches": "biqat_lms.api.get_batches",
	"lms.lms.utils.enroll_in_program": "biqat_lms.api.enroll_in_program",
	"lms.lms.utils.get_program_details": "biqat_lms.api.get_program_details",
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"biqat_lms.tasks.all"
# 	],
# 	"daily": [
# 		"biqat_lms.tasks.daily"
# 	],
# 	"hourly": [
# 		"biqat_lms.tasks.hourly"
# 	],
# 	"weekly": [
# 		"biqat_lms.tasks.weekly"
# 	],
# 	"monthly": [
# 		"biqat_lms.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "biqat_lms.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "biqat_lms.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "biqat_lms.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["biqat_lms.utils.before_request"]
# after_request = ["biqat_lms.utils.after_request"]

# Job Events
# ----------
# before_job = ["biqat_lms.utils.before_job"]
# after_job = ["biqat_lms.utils.after_job"]

# LMS single-page application customizations
# -------------------------------------------

page_renderer = ["biqat_lms.page_renderers.BiqatLMSRenderer"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"biqat_lms.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


scheduler_events = {"daily": ["biqat_lms.grading.daily_summary"]}

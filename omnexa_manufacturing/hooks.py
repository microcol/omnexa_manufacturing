app_name = "omnexa_manufacturing"
app_title = "ErpGenEx — Manufacturing"
app_publisher = "Omnexa"
app_description = "Manufacturing vertical"
app_email = "dev@omnexa.com"
app_license = "mit"

# Apps
# ------------------

required_apps = ["omnexa_core", "omnexa_accounting"]

# Each item in the list will be shown as an app in the apps page
add_to_apps_screen = [
	{
		"name": "omnexa_manufacturing",
		"logo": "/assets/omnexa_manufacturing/manufacturing.svg",
		"title": "Manufacturing",
		"route": "/app/manufacturing",
	}
]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/omnexa_manufacturing/css/omnexa_manufacturing.css"
# app_include_js = "/assets/omnexa_manufacturing/js/omnexa_manufacturing.js"

# include js, css files in header of web template
# web_include_css = "/assets/omnexa_manufacturing/css/omnexa_manufacturing.css"
# web_include_js = "/assets/omnexa_manufacturing/js/omnexa_manufacturing.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "omnexa_manufacturing/public/scss/website"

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
# app_include_icons = "omnexa_manufacturing/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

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
# 	"methods": "omnexa_manufacturing.utils.jinja_methods",
# 	"filters": "omnexa_manufacturing.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "omnexa_manufacturing.install.before_install"
# after_install = "omnexa_manufacturing.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "omnexa_manufacturing.uninstall.before_uninstall"
# after_uninstall = "omnexa_manufacturing.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "omnexa_manufacturing.utils.before_app_install"
# after_app_install = "omnexa_manufacturing.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "omnexa_manufacturing.utils.before_app_uninstall"
# after_app_uninstall = "omnexa_manufacturing.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "omnexa_manufacturing.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

permission_query_conditions = {
	"Manufacturing BOM": "omnexa_manufacturing.permissions.manufacturing_bom_query_conditions",
	"Manufacturing Routing": "omnexa_manufacturing.permissions.manufacturing_routing_query_conditions",
	"Work Center": "omnexa_manufacturing.permissions.work_center_query_conditions",
	"Work Order": "omnexa_manufacturing.permissions.work_order_query_conditions",
	"Manufacturing Product Profile": "omnexa_manufacturing.permissions.manufacturing_product_profile_query_conditions",
	"Work Order Cost Entry": "omnexa_manufacturing.permissions.work_order_cost_entry_query_conditions",
	"Work Order Material Entry": "omnexa_manufacturing.permissions.work_order_material_entry_query_conditions",
	"Work Order Scrap Entry": "omnexa_manufacturing.permissions.work_order_scrap_entry_query_conditions",
	"Production Log": "omnexa_manufacturing.permissions.production_log_query_conditions",
	"Manufacturing Quality Check": "omnexa_manufacturing.permissions.manufacturing_quality_check_query_conditions",
	"Manufacturing Rework Order": "omnexa_manufacturing.permissions.manufacturing_rework_order_query_conditions",
}

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Manufacturing BOM": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
	"Manufacturing Routing": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
	"Work Center": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
	"Work Order": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
	"Work Order Cost Entry": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
	"Work Order Material Entry": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
	"Work Order Scrap Entry": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
	"Production Log": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
	"Manufacturing Quality Check": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
	"Manufacturing Rework Order": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
	"Manufacturing Product Profile": {
		"before_validate": "omnexa_manufacturing.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_manufacturing.permissions.enforce_branch_access_for_doc",
	},
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"omnexa_manufacturing.tasks.all"
# 	],
# 	"daily": [
# 		"omnexa_manufacturing.tasks.daily"
# 	],
# 	"hourly": [
# 		"omnexa_manufacturing.tasks.hourly"
# 	],
# 	"weekly": [
# 		"omnexa_manufacturing.tasks.weekly"
# 	],
# 	"monthly": [
# 		"omnexa_manufacturing.tasks.monthly"
# 	],
# }
scheduler_events = {
	"hourly": [
		"omnexa_manufacturing.tasks.process_work_order_delay_alerts",
	]
}

# Testing
# -------

# before_tests = "omnexa_manufacturing.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "omnexa_manufacturing.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "omnexa_manufacturing.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
before_request = ["omnexa_manufacturing.license_gate.before_request"]
# after_request = ["omnexa_manufacturing.utils.after_request"]

# Job Events
# ----------
# before_job = ["omnexa_manufacturing.utils.before_job"]
# after_job = ["omnexa_manufacturing.utils.after_job"]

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
# 	"omnexa_manufacturing.auth.validate"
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


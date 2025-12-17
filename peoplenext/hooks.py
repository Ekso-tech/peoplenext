app_name = "peoplenext"
app_title = "peoplenext"
app_publisher = "Digifyme Tech solutions Pvt Ltd"
app_description = "Next Generation HRMS"
app_email = "connect@digifyme.tech"
app_license = "mit"

# Apps
# ------------------

# required_apps = []
fixtures = [
    {
        "doctype": "Workflow"
    }
]

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "peoplenext",
# 		"logo": "/assets/peoplenext/logo.png",
# 		"title": "peoplenext",
# 		"route": "/peoplenext",
# 		"has_permission": "peoplenext.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html

app_include_css = [
	"/assets/peoplenext/js/lib/leaflet_fullscreen/leaflet.fullscreen.css",
	"/assets/peoplenext/css/workspace_theme.css",
]

app_include_js = [
	"/assets/peoplenext/js/lib/leaflet_fullscreen/Leaflet.fullscreen.min.js",
	"peoplenext.bundle.js",
	# "/assets/peoplenext/js/workspace_theme.js",  # Temporarily disabled
]

# include js, css files in header of web template
# web_include_css = "/assets/peoplenext/css/peoplenext.css"
# web_include_js = "/assets/peoplenext/js/peoplenext.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "peoplenext/public/scss/website"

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
# app_include_icons = "peoplenext/public/icons.svg"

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
# 	"methods": "peoplenext.utils.jinja_methods",
# 	"filters": "peoplenext.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "peoplenext.install.before_install"
# after_install = "peoplenext.install.after_install"
after_install = "peoplenext.install.after_install"
before_migrate = "peoplenext.install.before_migrate"


# Uninstallation
# ------------

# before_uninstall = "peoplenext.uninstall.before_uninstall"
# after_uninstall = "peoplenext.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "peoplenext.utils.before_app_install"
# after_app_install = "peoplenext.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "peoplenext.utils.before_app_uninstall"
# after_app_uninstall = "peoplenext.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "peoplenext.notifications.get_notification_config"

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

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Job Offer": {
		"on_update": [
            "peoplenext.docevents.job_offer.on_update",
        ],
        "on_update_after_submit": [
            "peoplenext.docevents.job_offer.on_update",
        ],
	},
    "Appraisal": {
        "before_save": [
            "peoplenext.docevents.appraisal.before_save"
        ]
    },
    "Employee": {
        "on_update": [
            "peoplenext.docevents.employee.on_update"
        ]
    },
    "Attendance": {
        "before_save": [
            "peoplenext.docevents.attendance.before_save"
        ]
    }
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"peoplenext.tasks.all"
# 	],
# 	"daily": [
# 		"peoplenext.tasks.daily"
# 	],
# 	"hourly": [
# 		"peoplenext.tasks.hourly"
# 	],
# 	"weekly": [
# 		"peoplenext.tasks.weekly"
# 	],
# 	"monthly": [
# 		"peoplenext.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "peoplenext.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "peoplenext.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "peoplenext.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["peoplenext.utils.before_request"]
# after_request = ["peoplenext.utils.after_request"]

# Job Events
# ----------
# before_job = ["peoplenext.utils.before_job"]
# after_job = ["peoplenext.utils.after_job"]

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
# 	"peoplenext.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }
scheduler_events = {
    "daily": [
        "peoplenext.peoplenext.doctype.training_feedback.training_feedback.send_feedback_reminders",
        "peoplenext.peoplenext.doctype.training_effectiveness.training_effectiveness.send_effectiveness_reminders"
    ],
    "weekly": [
        "peoplenext.peoplenext.doctype.training_feedback.training_feedback.escalate_pending_feedback",
        "peoplenext.peoplenext.doctype.training_effectiveness.training_effectiveness.escalate_pending_evaluations",
        "peoplenext.peoplenext.doctype.training_effectiveness.training_effectiveness.create_effectiveness_evaluations"
    ]
}

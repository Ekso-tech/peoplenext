import frappe
from frappe.model.base_document import get_controller
from frappe.boot import get_marketplace_apps as original_get_marketplace_apps
from frappe.boot import get_link_title_doctypes as original_get_link_title_doctypes
from frappe.boot import get_link_preview_doctypes as original_get_link_preview_doctypes
from frappe.boot import get_success_action as original_get_success_action


def patched_load_desktop_data(bootinfo):
	from frappe.desk.desktop import get_workspace_sidebar_items

	bootinfo.allowed_workspaces = get_workspace_sidebar_items().get("pages")
	bootinfo.module_wise_workspaces = get_controller("Workspace").get_module_wise_workspaces()
	bootinfo.dashboards = get_permitted_dashboards(frappe.session.user)
	print(f"bootinfo.dashboards : {bootinfo.dashboards}")
	dashboards = [frappe.get_cached_doc('Dashboard', row.name) for row in bootinfo.dashboards]

	bootinfo.dashboard_chart_map = {
		chart.chart: _get_cached_doc('Dashboard Chart', chart.chart)
		for row in dashboards
		for chart in row.charts
	}
	bootinfo.number_card_map = {
		card.card: _get_cached_doc('Number Card', card.card)
		for row in dashboards
		for card in row.cards
	}

	bootinfo.doctype_meta_action_map = {}
	for chart_name, chart_doc in list(bootinfo.dashboard_chart_map.items()):
		if not chart_doc:
			bootinfo.dashboard_chart_map.pop(chart_name)
			continue
	
	# Add training pending approvals
	get_training_pending_approvals(bootinfo)

def get_navbar_configurations():
	configs = dict()
	try:
		navbar_settings = frappe.get_cached_doc("Navbar Settings", "Navbar Settings")
		configs["show_global_navbar"] = navbar_settings.show_global_navbar or 0
		configs["hide_sidebar_onload"] = navbar_settings.hide_sidebar_onload or 0
		configs["hide_logo_on_breadcrumb"] = navbar_settings.hide_logo_on_breadcrumb or 0
	except frappe.DoesNotExistError:
		frappe.clear_last_message()
		return configs

	return configs


def get_navbar_options(_user=None):
	if not _user:
		_user = frappe.session.user
	user_role_profile = frappe.get_cached_doc("User", _user).role_profile_name
	permitted_options = get_navbar_options_for_role_profile(user_role_profile)
	return build_nested_navbar(permitted_options)


def get_navbar_options_for_role_profile(user_role_profile):
	options = get_all_navbar_options()
	permitted_options = [
		option for option in options
		if not option.get("role_profiles", [])
		or any(row.role_profile == user_role_profile for row in option.get("role_profiles"))
	]
	return permitted_options


def get_all_navbar_options():
	options = frappe.db.get_all(
		"Navbar Entry",
		filters={"disabled": 0},
		fields=["name1", "label", "icon", "url", "parent1", "index"]
	)

	options = [
		frappe.get_cached_doc("Navbar Entry", row.get("name1"))
		for row in sorted(options, key=lambda x: x.get("index") or 0)
	]
	return options


def build_nested_navbar(options):
	root_items = [option for option in options if not option.get("parent1")]

	def build_item(option):
		item = {
			"label": option.label,
			"icon": option.icon or "menu",
			"url": option.url
		}

		children = [
			child for child in options
			if child.get("parent1") == option.name1
		]

		if children:
			children.sort(key=lambda x: x.index)
			item["submenu"] = [build_item(child) for child in children]

		return item

	navbar_structure = []
	for root_item in sorted(root_items, key=lambda x: x.index):
		navbar_structure.append(build_item(root_item))

	return navbar_structure


def _get_cached_doc(dt, dn):
	try:
		return frappe.get_cached_doc(dt, dn)
	except frappe.DoesNotExistError:
		frappe.clear_last_message()
		return None


def get_permitted_dashboards(user):
	dashboards = frappe.get_all("Dashboard", fields=['name'])
	permitted_dashboards = []
	user_roles = set(frappe.get_roles(user))

	frappe.flags.mute_messages = True
	for dashboard in dashboards:
		permitted_dashboards.append(dashboard)
	frappe.flags.mute_messages = False

	return permitted_dashboards


def get_letter_heads():
	letter_heads = {}
	for letter_head in frappe.get_all("Letter Head", fields=["name", "content", "footer"]):
		letter_heads.setdefault(
			letter_head.name, {"header": letter_head.content, "footer": letter_head.footer}
		)

	return letter_heads


def get_marketplace_apps():
	return original_get_marketplace_apps()


def get_link_title_doctypes():
	return original_get_link_title_doctypes()


def get_link_preview_doctypes():
	return original_get_link_preview_doctypes()


def get_success_action():
	return original_get_success_action()


def get_currency_docs():
	currency = frappe.qb.DocType("Currency")

	currency_docs = (
		frappe.qb.from_(currency)
		.select(
			currency.name,
			currency.fraction,
			currency.fraction_units,
			currency.number_format,
			currency.smallest_currency_fraction_value,
			currency.symbol,
			currency.symbol_on_right,
		)
		.where(currency.enabled == 1)
		.run(as_dict=1, update={"doctype": ":Currency"})
	)

	return currency_docs


def load_currency_docs(bootinfo):
	bootinfo.docs += get_currency_docs()


def get_layouts():
	# add routes for readable doctypes
	return frappe.get_all("DocType Layout", ["name", "route", "document_type"])


def add_layouts(bootinfo):
	bootinfo.doctype_layouts = get_layouts()


def get_training_pending_approvals(bootinfo):
	"""Add pending approval counts to bootinfo for training module"""
	from peoplenext.peoplenext.api.training_approvals import get_pending_approvals_for_user
	
	try:
		approvals = get_pending_approvals_for_user()
		bootinfo.training_pending_approvals = approvals
	except Exception:
		# If there's any error, set empty values
		bootinfo.training_pending_approvals = {
			"total": 0,
			"breakdown": {}
		}


import frappe.boot
frappe.boot.load_desktop_data = patched_load_desktop_data
frappe.boot.get_letter_heads = get_letter_heads
frappe.boot.get_marketplace_apps = get_marketplace_apps
frappe.boot.get_link_title_doctypes = get_link_title_doctypes
frappe.boot.get_link_preview_doctypes = get_link_preview_doctypes
frappe.boot.load_currency_docs = load_currency_docs
frappe.boot.add_layouts = add_layouts
frappe.boot.get_training_pending_approvals = get_training_pending_approvals

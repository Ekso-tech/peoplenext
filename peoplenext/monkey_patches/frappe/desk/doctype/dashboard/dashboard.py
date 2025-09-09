import frappe
import json
import frappe.desk.doctype.dashboard.dashboard


@frappe.whitelist()
def patched_get_permitted_charts(dashboard_name):
    permitted_charts = []
    dashboard = frappe.get_cached_doc("Dashboard", dashboard_name)
    for chart in dashboard.charts:
        chart_dict = frappe._dict()
        chart_dict.update(chart.as_dict())
        if chart_label := frappe.get_cached_doc("Dashboard Chart", chart.chart).custom_label:
            chart_dict["label"] = chart_label

        if dashboard.get("chart_options"):
            chart_dict.custom_options = dashboard.get("chart_options")

        permitted_charts.append(chart_dict)

    return permitted_charts


@frappe.whitelist()
def get_dashboard_filters(dashboard_name):
    dashboard = frappe.get_doc("Dashboard", dashboard_name)
    if dashboard.get("custom_filters"):
        return json.loads(dashboard.get("custom_filters"))
    return []


@frappe.whitelist()
def get_permitted_cards(dashboard_name):
    return frappe.get_cached_doc("Dashboard", dashboard_name).cards


@frappe.whitelist()
def get_default_value_for_filters(dashboard_name, user):
    dashboard = frappe.get_cached_doc("Dashboard", dashboard_name)

    if not dashboard.custom_filters:
        return {}
    filters_ = json.loads(dashboard.custom_filters)
    filters = set()
    for filter in filters_:
        filters.add(filter["fieldname"].lower())

    user_permissions_list = frappe.db.get_list(
        'User Permission', {"user": user}, ["allow", "for_value"])

    user_permissions = dict()
    for perm in user_permissions_list:
        if perm["allow"].lower() in filters: #check if user permission field present in filters
            user_permissions[perm['allow'].lower()] = perm['for_value']

    return user_permissions


frappe.desk.doctype.dashboard.dashboard.get_permitted_cards = get_permitted_cards
frappe.desk.doctype.dashboard.dashboard.get_permitted_charts = patched_get_permitted_charts
frappe.desk.doctype.dashboard.dashboard.get_dashboard_filters = get_dashboard_filters
frappe.desk.doctype.dashboard.dashboard.get_default_value_for_filters = get_default_value_for_filters

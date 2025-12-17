// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.query_reports["Training Need vs Fulfilment"] = {
	"filters": [
		{
			"fieldname": "from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.add_months(frappe.datetime.get_today(), -6)
		},
		{
			"fieldname": "to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.get_today()
		},
		{
			"fieldname": "employee",
			"label": __("Employee"),
			"fieldtype": "Link",
			"options": "Employee"
		},
		{
			"fieldname": "department",
			"label": __("Department"),
			"fieldtype": "Link",
			"options": "Department"
		},
		{
			"fieldname": "priority",
			"label": __("Priority"),
			"fieldtype": "Select",
			"options": "\nLow\nMedium\nHigh\nUrgent"
		},
		{
			"fieldname": "training_category",
			"label": __("Training Category"),
			"fieldtype": "Select",
			"options": "\nTechnical\nSoft Skills\nCompliance\nLeadership\nSafety\nOperational\nOthers"
		},
		{
			"fieldname": "fulfilment_status",
			"label": __("Fulfilment Status"),
			"fieldtype": "Select",
			"options": "\nFully Fulfilled\nPartially Fulfilled\nPlanned\nPending Fulfillment\nNot Fulfilled"
		}
	]
};


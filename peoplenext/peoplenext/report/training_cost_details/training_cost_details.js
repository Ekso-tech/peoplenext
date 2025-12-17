// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.query_reports["Training Cost Details"] = {
	"filters": [
		{
			"fieldname": "from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.add_months(frappe.datetime.get_today(), -3),
			"reqd": 1
		},
		{
			"fieldname": "to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.get_today(),
			"reqd": 1
		},
		{
			"fieldname": "training_event",
			"label": __("Training Event"),
			"fieldtype": "Link",
			"options": "Training Event"
		},
		{
			"fieldname": "training_topic",
			"label": __("Training Topic"),
			"fieldtype": "Link",
			"options": "Training Topic"
		},
		{
			"fieldname": "training_category",
			"label": __("Training Category"),
			"fieldtype": "Select",
			"options": "\nTechnical\nManagerial\nEHS\nLegal\nBehavioral"
		},
		{
			"fieldname": "department",
			"label": __("Department"),
			"fieldtype": "Link",
			"options": "Department"
		},
		{
			"fieldname": "status",
			"label": __("Status"),
			"fieldtype": "Select",
			"options": "\nScheduled\nCommunicated\nIn Progress\nCompleted\nCancelled\nPostponed"
		},
		{
			"fieldname": "group_by",
			"label": __("Group By"),
			"fieldtype": "Select",
			"options": "None\nTraining Event\nTraining Topic\nTraining Category\nDepartment\nStatus",
			"default": "None"
		}
	]
};


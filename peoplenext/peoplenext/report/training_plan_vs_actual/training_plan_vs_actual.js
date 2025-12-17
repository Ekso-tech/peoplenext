// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.query_reports["Training Plan vs Actual"] = {
	"filters": [
		{
			"fieldname": "training_plan",
			"label": __("Training Plan"),
			"fieldtype": "Link",
			"options": "Training Plan"
		},
		{
			"fieldname": "plan_year",
			"label": __("Year"),
			"fieldtype": "Int",
			"default": new Date().getFullYear()
		},
		{
			"fieldname": "plan_month",
			"label": __("Month"),
			"fieldtype": "Select",
			"options": "\nJanuary\nFebruary\nMarch\nApril\nMay\nJune\nJuly\nAugust\nSeptember\nOctober\nNovember\nDecember"
		},
		{
			"fieldname": "from_date",
			"label": __("From Date"),
			"fieldtype": "Date"
		},
		{
			"fieldname": "to_date",
			"label": __("To Date"),
			"fieldtype": "Date"
		},
		{
			"fieldname": "department",
			"label": __("Department"),
			"fieldtype": "Link",
			"options": "Department"
		}
	]
};


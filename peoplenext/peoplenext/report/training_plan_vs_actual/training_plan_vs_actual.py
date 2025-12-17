# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{
			"fieldname": "training_plan",
			"label": _("Training Plan"),
			"fieldtype": "Link",
			"options": "Training Plan",
			"width": 150
		},
		{
			"fieldname": "plan_month",
			"label": _("Month"),
			"fieldtype": "Data",
			"width": 100
		},
		{
			"fieldname": "plan_year",
			"label": _("Year"),
			"fieldtype": "Data",
			"width": 80
		},
		{
			"fieldname": "training_topic",
			"label": _("Training Topic"),
			"fieldtype": "Data",
			"width": 200
		},
		{
			"fieldname": "planned_date",
			"label": _("Planned Date"),
			"fieldtype": "Date",
			"width": 100
		},
		{
			"fieldname": "actual_date",
			"label": _("Actual Date"),
			"fieldtype": "Date",
			"width": 100
		},
		{
			"fieldname": "planned_participants",
			"label": _("Planned Participants"),
			"fieldtype": "Int",
			"width": 120
		},
		{
			"fieldname": "actual_participants",
			"label": _("Actual Participants"),
			"fieldtype": "Int",
			"width": 120
		},
		{
			"fieldname": "attendance_percentage",
			"label": _("Attendance %"),
			"fieldtype": "Percent",
			"width": 100
		},
		{
			"fieldname": "status",
			"label": _("Status"),
			"fieldtype": "Data",
			"width": 100
		},
		{
			"fieldname": "variance_days",
			"label": _("Variance (Days)"),
			"fieldtype": "Int",
			"width": 100
		}
	]


def get_data(filters):
	conditions = get_conditions(filters)
	
	data = frappe.db.sql(f"""
		SELECT 
			tp.name as training_plan,
			tp.plan_month,
			tp.plan_year,
			tpi.training_topic,
			tpi.training_date as planned_date,
			te.training_date as actual_date,
			tpi.expected_participants as planned_participants,
			te.total_participants as actual_participants,
			te.attendance_percentage,
			CASE 
				WHEN te.name IS NULL THEN 'Not Conducted'
				WHEN te.status = 'Completed' THEN 'Completed'
				WHEN te.status = 'Cancelled' THEN 'Cancelled'
				ELSE te.status
			END as status,
			DATEDIFF(te.training_date, tpi.training_date) as variance_days
		FROM `tabTraining Plan` tp
		INNER JOIN `tabTraining Plan Item` tpi ON tpi.parent = tp.name
		LEFT JOIN `tabTraining Event` te ON te.training_plan = tp.name 
			AND te.training_topic = tpi.training_topic
			AND te.training_date = tpi.training_date
		WHERE tp.docstatus = 1
		{conditions}
		ORDER BY tp.plan_year DESC, tp.plan_month DESC, tpi.training_date DESC
	""", as_dict=1)
	
	return data


def get_conditions(filters):
	conditions = []
	
	if filters.get("training_plan"):
		conditions.append(f"tp.name = '{filters.get('training_plan')}'")
	
	if filters.get("plan_year"):
		conditions.append(f"tp.plan_year = {filters.get('plan_year')}")
	
	if filters.get("plan_month"):
		conditions.append(f"tp.plan_month = '{filters.get('plan_month')}'")
	
	if filters.get("from_date"):
		conditions.append(f"tpi.training_date >= '{filters.get('from_date')}'")
	
	if filters.get("to_date"):
		conditions.append(f"tpi.training_date <= '{filters.get('to_date')}'")
	
	if filters.get("department"):
		conditions.append(f"tpi.department = '{filters.get('department')}'")
	
	return " AND " + " AND ".join(conditions) if conditions else ""


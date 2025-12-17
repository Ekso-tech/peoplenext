# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	chart = get_chart_data(data)
	summary = get_summary(data)
	return columns, data, None, chart, summary


def get_columns():
	return [
		{
			"fieldname": "training_need",
			"label": _("Training Need ID"),
			"fieldtype": "Link",
			"options": "Training Need",
			"width": 150
		},
		{
			"fieldname": "training_topic",
			"label": _("Training Topic"),
			"fieldtype": "Data",
			"width": 200
		},
		{
			"fieldname": "employee",
			"label": _("Employee"),
			"fieldtype": "Link",
			"options": "Employee",
			"width": 120
		},
		{
			"fieldname": "employee_name",
			"label": _("Employee Name"),
			"fieldtype": "Data",
			"width": 150
		},
		{
			"fieldname": "department",
			"label": _("Department"),
			"fieldtype": "Link",
			"options": "Department",
			"width": 120
		},
		{
			"fieldname": "need_identified_date",
			"label": _("Need Date"),
			"fieldtype": "Date",
			"width": 100
		},
		{
			"fieldname": "priority",
			"label": _("Priority"),
			"fieldtype": "Data",
			"width": 80
		},
		{
			"fieldname": "status",
			"label": _("Need Status"),
			"fieldtype": "Data",
			"width": 100
		},
		{
			"fieldname": "training_event",
			"label": _("Training Event"),
			"fieldtype": "Link",
			"options": "Training Event",
			"width": 150
		},
		{
			"fieldname": "training_date",
			"label": _("Training Date"),
			"fieldtype": "Date",
			"width": 100
		},
		{
			"fieldname": "attended",
			"label": _("Attended"),
			"fieldtype": "Data",
			"width": 80
		},
		{
			"fieldname": "feedback_rating",
			"label": _("Feedback Rating"),
			"fieldtype": "Float",
			"width": 120
		},
		{
			"fieldname": "effectiveness_rating",
			"label": _("Effectiveness Rating"),
			"fieldtype": "Float",
			"width": 150
		},
		{
			"fieldname": "fulfilment_status",
			"label": _("Fulfilment Status"),
			"fieldtype": "Data",
			"width": 120
		},
		{
			"fieldname": "days_to_fulfil",
			"label": _("Days to Fulfil"),
			"fieldtype": "Int",
			"width": 100
		}
	]


def get_data(filters):
	conditions = get_conditions(filters)
	
	data = frappe.db.sql(f"""
		SELECT 
			tn.name as training_need,
			tn.training_topic,
			tn.employee,
			tn.employee_name,
			tn.department,
			tn.need_identified_date,
			tn.priority,
			tn.status,
			te.name as training_event,
			te.training_date,
			CASE 
				WHEN ta.attendance_status = 'Present' THEN 'Yes'
				WHEN ta.attendance_status IS NOT NULL THEN 'No'
				ELSE 'N/A'
			END as attended,
			tf.overall_rating as feedback_rating,
			tef.manager_rating as effectiveness_rating,
			CASE 
				WHEN tn.status = 'Completed' AND ta.attendance_status = 'Present' 
					AND tf.overall_rating IS NOT NULL 
					AND tef.manager_rating IS NOT NULL THEN 'Fully Fulfilled'
				WHEN tn.status = 'Completed' AND ta.attendance_status = 'Present' THEN 'Partially Fulfilled'
				WHEN tn.status = 'Planned' THEN 'Planned'
				WHEN tn.status = 'Approved' THEN 'Pending Fulfillment'
				ELSE 'Not Fulfilled'
			END as fulfilment_status,
			DATEDIFF(te.training_date, tn.need_identified_date) as days_to_fulfil
		FROM `tabTraining Need` tn
		LEFT JOIN `tabTraining Event` te ON te.training_need = tn.name
		LEFT JOIN `tabTraining Attendance` ta ON ta.training_event = te.name 
			AND ta.employee = tn.employee
		LEFT JOIN `tabTraining Feedback` tf ON tf.training_event = te.name 
			AND tf.employee = tn.employee
			AND tf.feedback_status = 'Submitted'
		LEFT JOIN `tabTraining Effectiveness` tef ON tef.training_event = te.name 
			AND tef.employee = tn.employee
			AND tef.evaluation_status = 'Completed'
		WHERE 1=1
		{conditions}
		ORDER BY tn.need_identified_date DESC, tn.priority DESC
	""", as_dict=1)
	
	return data


def get_conditions(filters):
	conditions = []
	
	if filters.get("employee"):
		conditions.append(f"tn.employee = '{filters.get('employee')}'")
	
	if filters.get("department"):
		conditions.append(f"tn.department = '{filters.get('department')}'")
	
	if filters.get("from_date"):
		conditions.append(f"tn.need_identified_date >= '{filters.get('from_date')}'")
	
	if filters.get("to_date"):
		conditions.append(f"tn.need_identified_date <= '{filters.get('to_date')}'")
	
	if filters.get("priority"):
		conditions.append(f"tn.priority = '{filters.get('priority')}'")
	
	if filters.get("training_category"):
		conditions.append(f"tn.training_category = '{filters.get('training_category')}'")
	
	if filters.get("fulfilment_status"):
		# This is a calculated field, so we need to handle it differently
		pass
	
	return " AND " + " AND ".join(conditions) if conditions else ""


def get_chart_data(data):
	if not data:
		return None
	
	# Count by fulfilment status
	status_count = {}
	for row in data:
		status = row.get("fulfilment_status")
		status_count[status] = status_count.get(status, 0) + 1
	
	chart = {
		"data": {
			"labels": list(status_count.keys()),
			"datasets": [
				{
					"name": "Training Needs",
					"values": list(status_count.values())
				}
			]
		},
		"type": "donut",
		"colors": ["#29CD42", "#4C9AFF", "#FFA500", "#FF5733", "#C0C0C0"]
	}
	
	return chart


def get_summary(data):
	if not data:
		return []
	
	total_needs = len(data)
	fully_fulfilled = len([d for d in data if d.get("fulfilment_status") == "Fully Fulfilled"])
	partially_fulfilled = len([d for d in data if d.get("fulfilment_status") == "Partially Fulfilled"])
	pending = len([d for d in data if d.get("fulfilment_status") == "Pending Fulfillment"])
	not_fulfilled = len([d for d in data if d.get("fulfilment_status") == "Not Fulfilled"])
	
	fulfilment_rate = ((fully_fulfilled + partially_fulfilled) / total_needs * 100) if total_needs > 0 else 0
	
	summary = [
		{
			"value": total_needs,
			"label": _("Total Training Needs"),
			"indicator": "blue",
			"datatype": "Int"
		},
		{
			"value": fully_fulfilled,
			"label": _("Fully Fulfilled"),
			"indicator": "green",
			"datatype": "Int"
		},
		{
			"value": partially_fulfilled,
			"label": _("Partially Fulfilled"),
			"indicator": "orange",
			"datatype": "Int"
		},
		{
			"value": pending,
			"label": _("Pending Fulfillment"),
			"indicator": "yellow",
			"datatype": "Int"
		},
		{
			"value": not_fulfilled,
			"label": _("Not Fulfilled"),
			"indicator": "red",
			"datatype": "Int"
		},
		{
			"value": fulfilment_rate,
			"label": _("Fulfilment Rate (%)"),
			"indicator": "blue",
			"datatype": "Percent"
		}
	]
	
	return summary


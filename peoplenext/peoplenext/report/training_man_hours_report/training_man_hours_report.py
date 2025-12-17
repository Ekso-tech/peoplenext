# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	columns = get_columns(filters)
	data = get_data(filters)
	chart = get_chart_data(data, filters)
	return columns, data, None, chart


def get_columns(filters):
	columns = [
		{
			"fieldname": "employee",
			"label": _("Employee ID"),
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
			"width": 150
		}
	]
	
	if not filters.get("group_by") or filters.get("group_by") == "Employee":
		columns.extend([
			{
				"fieldname": "total_trainings",
				"label": _("Total Trainings"),
				"fieldtype": "Int",
				"width": 120
			},
			{
				"fieldname": "total_hours",
				"label": _("Total Hours"),
				"fieldtype": "Float",
				"width": 120
			},
			{
				"fieldname": "average_hours_per_training",
				"label": _("Avg Hours/Training"),
				"fieldtype": "Float",
				"width": 150
			}
		])
	
	return columns


def get_data(filters):
	conditions = get_conditions(filters)
	
	if filters.get("group_by") == "Department":
		data = frappe.db.sql(f"""
			SELECT 
				ta.department,
				COUNT(DISTINCT ta.employee) as total_employees,
				COUNT(DISTINCT ta.training_event) as total_trainings,
				SUM(ta.duration_hours) as total_hours,
				AVG(ta.duration_hours) as average_hours_per_training
			FROM `tabTraining Attendance` ta
			WHERE ta.attendance_status = 'Present'
			{conditions}
			GROUP BY ta.department
			ORDER BY total_hours DESC
		""", as_dict=1)
	elif filters.get("group_by") == "Training":
		data = frappe.db.sql(f"""
			SELECT 
				ta.training_event,
				ta.training_topic,
				ta.training_date,
				COUNT(ta.employee) as total_participants,
				SUM(ta.duration_hours) as total_man_hours,
				AVG(ta.duration_hours) as average_hours
			FROM `tabTraining Attendance` ta
			WHERE ta.attendance_status = 'Present'
			{conditions}
			GROUP BY ta.training_event
			ORDER BY ta.training_date DESC
		""", as_dict=1)
	else:  # Employee
		data = frappe.db.sql(f"""
			SELECT 
				ta.employee,
				ta.employee_name,
				ta.department,
				COUNT(ta.training_event) as total_trainings,
				SUM(ta.duration_hours) as total_hours,
				AVG(ta.duration_hours) as average_hours_per_training
			FROM `tabTraining Attendance` ta
			WHERE ta.attendance_status = 'Present'
			{conditions}
			GROUP BY ta.employee
			ORDER BY total_hours DESC
		""", as_dict=1)
	
	return data


def get_conditions(filters):
	conditions = []
	
	if filters.get("employee"):
		conditions.append(f"ta.employee = '{filters.get('employee')}'")
	
	if filters.get("department"):
		conditions.append(f"ta.department = '{filters.get('department')}'")
	
	if filters.get("from_date"):
		conditions.append(f"ta.training_date >= '{filters.get('from_date')}'")
	
	if filters.get("to_date"):
		conditions.append(f"ta.training_date <= '{filters.get('to_date')}'")
	
	if filters.get("training_event"):
		conditions.append(f"ta.training_event = '{filters.get('training_event')}'")
	
	return " AND " + " AND ".join(conditions) if conditions else ""


def get_chart_data(data, filters):
	if not data:
		return None
	
	if filters.get("group_by") == "Department":
		labels = [d.get("department") or "No Department" for d in data]
		values = [d.get("total_hours") for d in data]
	elif filters.get("group_by") == "Training":
		labels = [d.get("training_topic")[:20] for d in data[:10]]  # Top 10
		values = [d.get("total_man_hours") for d in data[:10]]
	else:  # Employee
		labels = [d.get("employee_name") for d in data[:10]]  # Top 10
		values = [d.get("total_hours") for d in data[:10]]
	
	chart = {
		"data": {
			"labels": labels,
			"datasets": [
				{
					"name": "Training Hours",
					"values": values
				}
			]
		},
		"type": "bar",
		"colors": ["#29CD42"]
	}
	
	return chart


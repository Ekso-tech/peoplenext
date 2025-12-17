# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

"""
Script to create training needs in approved status:
1. 5 employees on topic "Communication skills basic" with category "Behavioral"
2. 5 employees on topic "Management skills" with category "Managerial"
Employees are randomly selected from those created on 2025-12-08
"""

import frappe
from frappe import _
import random
from frappe.utils import today


def create_training_needs():
	"""Create training needs for employees"""
	
	# Get employees created on 2025-12-08
	creation_date = "2025-12-08"
	employees = frappe.get_all(
		"Employee",
		filters={
			"creation": ["like", f"{creation_date}%"]
		},
		fields=["name", "employee_name", "user_id"]
	)
	
	if not employees:
		frappe.throw(_("No employees found with creation date {0}").format(creation_date))
	
	if len(employees) < 5:
		frappe.throw(_("Only {0} employees found. Need at least 5 employees.").format(len(employees)))
	
	# Shuffle employees for random selection
	random.shuffle(employees)
	
	# Select 5 employees for Communication skills basic
	comm_employees = employees[:5]
	
	# Select 5 employees for Management skills (can be same or different)
	# If we have 10+ employees, use different ones, otherwise use same
	if len(employees) >= 10:
		mgmt_employees = employees[5:10]
	else:
		# Re-shuffle and pick 5 (may include some same employees)
		random.shuffle(employees)
		mgmt_employees = employees[:5]
	
	# Ensure Training Topics exist, create if not
	comm_topic = ensure_training_topic("Communication skills basic")
	mgmt_topic = ensure_training_topic("Management skills")
	
	# Get a default user for identified_by (use Administrator or first available user)
	default_user = frappe.db.get_value("User", {"name": "Administrator"}, "name") or frappe.db.get_value("User", {"enabled": 1}, "name")
	if not default_user:
		frappe.throw(_("No user found for 'identified_by' field"))
	
	created_count = 0
	skipped_count = 0
	errors = []
	
	# Create training needs for Communication skills basic
	print(f"\nCreating training needs for 'Communication skills basic' (Behavioral)...")
	for emp in comm_employees:
		try:
			# Check if training need already exists for this employee and topic
			existing = frappe.db.exists("Training Need", {
				"employee": emp.name,
				"training_topic": comm_topic,
				"status": ["!=", "Cancelled"]
			})
			
			if existing:
				print(f"  Skipping {emp.employee_name} - Training need already exists")
				skipped_count += 1
				continue
			
			# Get employee details
			emp_doc = frappe.get_doc("Employee", emp.name)
			
			# Create training need
			tn_doc = frappe.new_doc("Training Need")
			tn_doc.employee = emp.name
			tn_doc.employee_name = emp_doc.employee_name
			tn_doc.department = emp_doc.department
			tn_doc.designation = emp_doc.designation
			tn_doc.identified_by = default_user
			tn_doc.identification_source = "HOD"
			tn_doc.need_identified_date = today()
			tn_doc.priority = random.choice(["Low", "Medium", "High"])
			tn_doc.training_topic = comm_topic
			tn_doc.training_description = "Basic communication skills training to improve verbal and written communication abilities."
			tn_doc.skills_to_develop = "Verbal communication, Written communication, Presentation skills, Active listening"
			tn_doc.justification = "Essential skill for professional development and effective workplace communication."
			tn_doc.training_category = "Behavioral"
			tn_doc.training_type = random.choice(["Internal", "External", "Online"])
			tn_doc.preferred_duration = random.choice(["1 Day", "2 Days", "3 Days"])
			tn_doc.preferred_timeframe = random.choice(["Within 1 Month", "Within 3 Months"])
			tn_doc.status = "Approved"
			tn_doc.hod_approval = 1
			tn_doc.hod_approved_by = default_user
			tn_doc.hod_approval_date = today()
			tn_doc.hr_approval = 1
			tn_doc.hr_approved_by = default_user
			tn_doc.hr_approval_date = today()
			tn_doc.number_of_participants = 1
			
			tn_doc.insert(ignore_permissions=True)
			frappe.db.commit()
			
			print(f"  ✓ Created training need for {emp.employee_name}: {tn_doc.name}")
			created_count += 1
			
		except Exception as e:
			error_msg = f"Error creating training need for {emp.employee_name}: {str(e)}"
			print(f"  ✗ {error_msg}")
			errors.append(error_msg)
			frappe.log_error(error_msg, "Create Training Needs - Communication Skills")
	
	# Create training needs for Management skills
	print(f"\nCreating training needs for 'Management skills' (Managerial)...")
	for emp in mgmt_employees:
		try:
			# Check if training need already exists for this employee and topic
			existing = frappe.db.exists("Training Need", {
				"employee": emp.name,
				"training_topic": mgmt_topic,
				"status": ["!=", "Cancelled"]
			})
			
			if existing:
				print(f"  Skipping {emp.employee_name} - Training need already exists")
				skipped_count += 1
				continue
			
			# Get employee details
			emp_doc = frappe.get_doc("Employee", emp.name)
			
			# Create training need
			tn_doc = frappe.new_doc("Training Need")
			tn_doc.employee = emp.name
			tn_doc.employee_name = emp_doc.employee_name
			tn_doc.department = emp_doc.department
			tn_doc.designation = emp_doc.designation
			tn_doc.identified_by = default_user
			tn_doc.identification_source = "HOD"
			tn_doc.need_identified_date = today()
			tn_doc.priority = random.choice(["Medium", "High", "Urgent"])
			tn_doc.training_topic = mgmt_topic
			tn_doc.training_description = "Management skills training to enhance leadership, team management, and decision-making capabilities."
			tn_doc.skills_to_develop = "Leadership, Team management, Decision making, Strategic thinking, Conflict resolution"
			tn_doc.justification = "Critical for effective team leadership and organizational success."
			tn_doc.training_category = "Managerial"
			tn_doc.training_type = random.choice(["Internal", "External", "Online"])
			tn_doc.preferred_duration = random.choice(["2 Days", "3 Days", "1 Week"])
			tn_doc.preferred_timeframe = random.choice(["Within 1 Month", "Within 3 Months", "Within 6 Months"])
			tn_doc.status = "Approved"
			tn_doc.hod_approval = 1
			tn_doc.hod_approved_by = default_user
			tn_doc.hod_approval_date = today()
			tn_doc.hr_approval = 1
			tn_doc.hr_approved_by = default_user
			tn_doc.hr_approval_date = today()
			tn_doc.number_of_participants = 1
			
			tn_doc.insert(ignore_permissions=True)
			frappe.db.commit()
			
			print(f"  ✓ Created training need for {emp.employee_name}: {tn_doc.name}")
			created_count += 1
			
		except Exception as e:
			error_msg = f"Error creating training need for {emp.employee_name}: {str(e)}"
			print(f"  ✗ {error_msg}")
			errors.append(error_msg)
			frappe.log_error(error_msg, "Create Training Needs - Management Skills")
	
	# Print summary
	print(f"\n{'='*60}")
	print(f"Summary:")
	print(f"  Total employees found: {len(employees)}")
	print(f"  Training needs created: {created_count}")
	print(f"  Training needs skipped: {skipped_count}")
	if errors:
		print(f"  Errors: {len(errors)}")
		for error in errors:
			print(f"    - {error}")
	print(f"{'='*60}\n")
	
	return {
		"created": created_count,
		"skipped": skipped_count,
		"errors": len(errors)
	}


def ensure_training_topic(topic_name):
	"""Ensure training topic exists, create if not"""
	if frappe.db.exists("Training Topic", {"name": topic_name}):
		return topic_name
	
	# Create training topic
	topic_doc = frappe.new_doc("Training Topic")
	topic_doc.topic = topic_name
	topic_doc.insert(ignore_permissions=True)
	frappe.db.commit()
	
	print(f"Created Training Topic: {topic_name}")
	return topic_name


if __name__ == "__main__":
	create_training_needs()


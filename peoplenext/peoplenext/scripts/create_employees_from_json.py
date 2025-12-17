#!/usr/bin/env python3
"""
Script to create employees and users from JSON data
Usage: bench execute peoplenext.peoplenext.scripts.create_employees_from_json.create_employees
"""

import frappe
import json
import re
from frappe.utils import getdate


def create_employees():
	"""
	Create employees and users from JSON data
	"""
	# Employee data
	employee_data = [
		{"employee name": "Arumuganainar P", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Krishnasamy S", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Ramasubramanian C R", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Ganesh K S", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Anandan S", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Ramasamy C V R", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Mariappan K", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Muthusami A", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Sivakumar P", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Selvadurai D", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Balasubramanian S", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Vikram P", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Patchirajan M", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Rajagandhi J", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Ambalavanan B", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Joseph S", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Peer Mohamed J", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Raju N", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Sivankumar T K", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Karuppasamy L", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Jebaraj Chelliah G", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Ganesan A", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Kannan S", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Muthukumar K", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Mariappan V", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Rajan R", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Jeyaraman K", "DOB": "1989-09-29", "DOJ": "2015-01-01"},
		{"employee name": "Sunder Raj T", "DOB": "1989-09-29", "DOJ": "2015-01-01"}
	]
	
	# Get default company
	default_company = frappe.db.get_single_value("Global Defaults", "default_company")
	if not default_company:
		# Try to get any company
		companies = frappe.get_all("Company", limit=1)
		if companies:
			default_company = companies[0].name
		else:
			frappe.throw("No company found. Please create a company first.")
	
	# Ensure Gender records exist
	gender_options = ["Male", "Female", "Other"]
	for gender_name in gender_options:
		if not frappe.db.exists("Gender", gender_name):
			gender_doc = frappe.new_doc("Gender")
			gender_doc.gender = gender_name
			gender_doc.insert(ignore_permissions=True, ignore_if_duplicate=True)
	
	# Get or set default gender (Male)
	default_gender = "Male"
	if not frappe.db.exists("Gender", default_gender):
		gender_doc = frappe.new_doc("Gender")
		gender_doc.gender = default_gender
		gender_doc.insert(ignore_permissions=True, ignore_if_duplicate=True)
	
	# Ensure Employee role exists
	if not frappe.db.exists("Role", "Employee"):
		frappe.throw("Employee role does not exist. Please ensure ERPNext/HRMS is properly installed.")
	
	# Track created emails to handle duplicates
	created_emails = {}
	
	success_count = 0
	error_count = 0
	skipped_count = 0
	
	for emp_data in employee_data:
		try:
			employee_name = emp_data.get("employee name", "").strip()
			dob = emp_data.get("DOB", "")
			doj = emp_data.get("DOJ", "")
			
			if not employee_name:
				print(f"Skipping: Empty employee name")
				skipped_count += 1
				continue
			
			# Parse name into first_name, middle_name, last_name
			name_parts = employee_name.split()
			first_name = name_parts[0] if name_parts else ""
			middle_name = " ".join(name_parts[1:-1]) if len(name_parts) > 2 else ""
			last_name = name_parts[-1] if len(name_parts) > 1 else ""
			
			# Generate email from name: firstname.lastname@spic.dev
			# Clean name parts for email (remove special chars, convert to lowercase)
			first_name_clean = re.sub(r'[^a-zA-Z]', '', first_name).lower()
			last_name_clean = re.sub(r'[^a-zA-Z]', '', last_name).lower()
			
			# If no last name, use first name only
			if not last_name_clean:
				last_name_clean = first_name_clean
			
			base_email = f"{first_name_clean}.{last_name_clean}@spic.dev"
			
			# Handle duplicate emails
			email = base_email
			counter = 1
			while email in created_emails or frappe.db.exists("User", email) or frappe.db.exists("Employee", {"company_email": email}):
				email = f"{first_name_clean}.{last_name_clean}{counter}@spic.dev"
				counter += 1
			
			created_emails[email] = True
			
			# Check if employee already exists
			existing_employee = frappe.db.exists("Employee", {"employee_name": employee_name})
			if existing_employee:
				print(f"Skipping: Employee '{employee_name}' already exists")
				skipped_count += 1
				continue
			
			# Check if user already exists
			if frappe.db.exists("User", email):
				print(f"Skipping: User with email '{email}' already exists")
				skipped_count += 1
				continue
			
			# Create User first
			user = frappe.new_doc("User")
			user.update({
				"email": email,
				"first_name": first_name,
				"middle_name": middle_name,
				"last_name": last_name,
				"enabled": 1,
				"send_welcome_email": 0,
				"user_type": "System User"
			})
			user.insert(ignore_permissions=True)
			
			# Add Employee role (add_roles will ignore if role already exists)
			user.add_roles("Employee")
			user.save(ignore_permissions=True)
			
			# Create Employee
			employee = frappe.new_doc("Employee")
			employee.update({
				"first_name": first_name,
				"middle_name": middle_name,
				"last_name": last_name,
				"date_of_birth": getdate(dob),
				"date_of_joining": getdate(doj),
				"company": default_company,
				"company_email": email,
				"prefered_contact_email": "Company Email",
				"prefered_email": email,
				"user_id": email,
				"status": "Active",
				"gender": default_gender  # Default, can be updated later
			})
			employee.insert(ignore_permissions=True)
			employee.save(ignore_permissions=True)
			
			print(f"✓ Created: {employee_name} - {email} (Employee: {employee.name})")
			success_count += 1
			
		except Exception as e:
			print(f"✗ Error creating employee '{employee_name}': {str(e)}")
			frappe.log_error(f"Error creating employee: {employee_name}", "Employee Creation Error")
			error_count += 1
	
	print("\n" + "="*60)
	print(f"Summary:")
	print(f"  Successfully created: {success_count}")
	print(f"  Errors: {error_count}")
	print(f"  Skipped: {skipped_count}")
	print(f"  Total processed: {len(employee_data)}")
	print("="*60)
	
	return {
		"success": success_count,
		"errors": error_count,
		"skipped": skipped_count,
		"total": len(employee_data)
	}


if __name__ == "__main__":
	create_employees()


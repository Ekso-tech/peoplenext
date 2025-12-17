from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe import _

def after_install():
	create_custom_fields(get_custom_fields(), ignore_validate=True)
	create_training_role_profiles()

def get_custom_fields():
	"""HR specific custom fields that need to be added to the masters in ERPNext"""
	return {
		"Department": [
			{
				"fieldname": "appraisal_approver",
				"fieldtype": "Link",
				"label": _("Appraisal Approver"),
				"options": "Employee",
				"insert_after": "expense_approvers",
			},
		],
	}


def create_training_role_profiles():
	"""Create or update role profiles for Training module approvals"""
	import frappe
	
	# Define role profiles for training approvals
	role_profiles = {
		"Training HR": {
			"roles": ["HR Manager", "HR User"],
			"description": "Role profile for HR personnel who approve training plans, budgets, and events"
		},
		"Training WTD": {
			"roles": ["WTD"],
			"description": "Role profile for WTD (Works & Technical Director) who approve training budgets and events"
		},
		"Training VPCA": {
			"roles": ["VPCA"],
			"description": "Role profile for VPCA (Vice President - Corporate Affairs) who provide final approval for training budgets and events"
		}
	}
	
	for profile_name, profile_data in role_profiles.items():
		try:
			# Check if role profile exists
			if frappe.db.exists("Role Profile", profile_name):
				# Update existing role profile
				role_profile = frappe.get_doc("Role Profile", profile_name)
				existing_roles = {role.role for role in role_profile.roles}
				expected_roles = set(profile_data["roles"])
				
				# Only update if roles have changed
				if existing_roles != expected_roles:
					# Clear existing roles
					role_profile.roles = []
					
					# Add new roles
					for role in profile_data["roles"]:
						if frappe.db.exists("Role", role):
							role_profile.append("roles", {"role": role})
						else:
							frappe.log_error(
								f"Role '{role}' does not exist. Skipping for role profile '{profile_name}'.",
								"Role Profile Creation"
							)
					
					if len(role_profile.roles) > 0:
						role_profile.save(ignore_permissions=True)
						frappe.db.commit()
						frappe.log_error(
							f"Updated role profile '{profile_name}' with {len(role_profile.roles)} role(s).",
							"Role Profile Update"
						)
			else:
				# Create new role profile
				role_profile = frappe.get_doc({
					"doctype": "Role Profile",
					"role_profile": profile_name
				})
				
				# Add roles
				valid_roles = []
				for role in profile_data["roles"]:
					if frappe.db.exists("Role", role):
						role_profile.append("roles", {"role": role})
						valid_roles.append(role)
					else:
						frappe.log_error(
							f"Role '{role}' does not exist. Skipping for role profile '{profile_name}'.",
							"Role Profile Creation"
						)
				
				if len(role_profile.roles) > 0:
					role_profile.insert(ignore_permissions=True)
					frappe.db.commit()
					frappe.log_error(
						f"Created role profile '{profile_name}' with roles: {', '.join(valid_roles)}.",
						"Role Profile Creation"
					)
				else:
					frappe.log_error(
						f"Could not create role profile '{profile_name}'. No valid roles found.",
						"Role Profile Creation Error"
					)
		except Exception as e:
			frappe.log_error(
				f"Error creating/updating role profile '{profile_name}': {str(e)}",
				"Role Profile Creation Error"
			)
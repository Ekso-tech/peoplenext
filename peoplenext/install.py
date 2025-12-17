from peoplenext.constants import setup_custom_field, create_property_setter
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from peoplenext.setup import create_training_role_profiles

def after_install():
	setup_custom_field()
	create_property_setter()
	create_custom_fields(get_custom_fields(), ignore_validate=True)
	create_training_role_profiles()


def before_migrate():
	setup_custom_field()

def after_migrate():
	create_property_setter()

def get_custom_fields():
	"""HR specific custom fields that need to be added to the masters in ERPNext"""
	return {
		"Department": [
			{
				"fieldname": "appraisal_approver",
				"fieldtype": "Link",
				"label": "Appraisal Approver",
				"options": "User",
				"insert_after": "expense_approvers",
			},
		],
		"Employee": [
			{
				"fieldname": "appraisal_approver",
				"fieldtype": "Link",
				"label": "Appraisal Approver",
				"options": "User",
				"insert_after": "shift_request_approver",
			},
		]
	}
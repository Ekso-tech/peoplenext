from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

def after_install():
	create_custom_fields(get_custom_fields(), ignore_validate=True)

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
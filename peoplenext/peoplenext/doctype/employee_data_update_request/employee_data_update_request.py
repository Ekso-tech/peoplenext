# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe	
from frappe.model.document import Document


class EmployeeDataUpdateRequest(Document):
	def validate(self):
		pass
	def on_submit(self):
		employee = frappe.get_doc("Employee", self.employee)
		fields_to_update = []
		meta = frappe.get_meta(self.doctype)
		fields = meta.get('fields')
		# To get just the field names
		fields_to_update = [field.fieldname for field in fields if field.fieldname not in ('amended_from','workflow_state')]
		for field in fields_to_update:
			if self.get(field):
				employee.set(field, self.get(field))
		employee.save(True)

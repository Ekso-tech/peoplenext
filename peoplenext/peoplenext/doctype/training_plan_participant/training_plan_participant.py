# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class TrainingPlanParticipant(Document):
	def validate(self):
		# Auto-populate employee details from training need
		if self.training_need and not self.employee:
			try:
				need = frappe.get_doc("Training Need", self.training_need)
				if need.employee:
					self.employee = need.employee
					self.employee_name = need.employee_name
					self.department = need.department
			except frappe.DoesNotExistError:
				pass
		
		# Auto-populate employee name and department from employee
		if self.employee and not self.employee_name:
			try:
				emp = frappe.get_doc("Employee", self.employee)
				self.employee_name = emp.employee_name
				if not self.department:
					self.department = emp.department
				if not self.designation:
					self.designation = emp.designation
			except frappe.DoesNotExistError:
				pass


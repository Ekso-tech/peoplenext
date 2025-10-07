# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class MealRequest(Document):
	def before_save(self):
		frappe.throw("Cannot Save Meal Request...")

	@frappe.whitelist()
	def fetch_employee_meal_details(self, employee_id):
		result = []
		if employee_id:
			food_request = frappe.get_all("Employee Food Order", {"employee": employee_id, "date": frappe.utils.nowdate()})
			if food_request:
				food_request = frappe.get_doc("Employee Food Order", food_request[0].name)
				result = {
					"status": food_request.status,
					"items": []
				}
				for item in food_request.food_order_detail:
					result["items"].append({
						"item_name": item.food,
						"qty": item.quantity,
						"availed": item.availed if food_request.status != "Pending" else 1,
					})
			else:
				result = {}
		return result
	
	@frappe.whitelist()
	def submit_meal_request(self):
		print(f"Employee => {self.employee_id} => {len(self.items)}")
		if self.employee_id:
			item_mapping = {row.item_name:row for row in self.items}
			food_request = frappe.get_all("Employee Food Order", {"employee": self.employee_id, "date": frappe.utils.nowdate()})
			if food_request:
				food_request = frappe.get_doc("Employee Food Order", food_request[0].name)
				for item in food_request.food_order_detail:
					if item.food in item_mapping:
						item.availed = item_mapping[item.food].availed
				food_request.status = "Availed"
				food_request.save(True)
		return {
			"status": "green",
			"data": food_request.as_dict()
		}
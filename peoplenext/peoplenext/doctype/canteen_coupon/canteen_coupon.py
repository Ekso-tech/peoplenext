# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class CanteenCoupon(Document):
	def validate(self):
		self.calculate_coupon_value()
	
	def calculate_coupon_value(self):
		"""Calculate coupon value based on food item and coupon type"""
		if not self.food_item:
			return
		
		food_item = frappe.get_doc("Food Item", self.food_item)
		
		if self.coupon_type == "Subsidized":
			self.coupon_value = food_item.subsidized_price or 0
		else:
			self.coupon_value = food_item.non_subsidized_price or 0
	
	def redeem(self):
		"""Mark coupon as redeemed"""
		if self.status == "Redeemed":
			frappe.throw(_("Coupon has already been redeemed"))
		
		if self.status == "Expired":
			frappe.throw(_("Cannot redeem an expired coupon"))
		
		self.status = "Redeemed"
		self.redeemed_at = now_datetime()
		self.redeemed_by = frappe.session.user
		self.save(ignore_permissions=True)


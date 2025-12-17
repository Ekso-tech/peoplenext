# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime, getdate


class CouponToken(Document):
	def validate(self):
		self.calculate_token_value()
	
	def calculate_token_value(self):
		"""Calculate token value based on coupon type and date"""
		if not self.coupon_type or not self.token_date:
			return
		
		# Get default food item price from configuration or use a standard value
		config = frappe.get_single("Configuration")
		
		if self.coupon_type == "Subsidized":
			# Try to get subsidized price from config or use default
			self.token_value = getattr(config, "default_subsidized_price", 0) or 0
		else:
			# Try to get non-subsidized price from config or use default
			self.token_value = getattr(config, "default_non_subsidized_price", 0) or 0
	
	def redeem(self):
		"""Mark token as redeemed"""
		if self.status == "Redeemed":
			frappe.throw(_("Token has already been redeemed"))
		
		if self.status == "Expired":
			frappe.throw(_("Cannot redeem an expired token"))
		
		# Check if token date is valid
		today = getdate()
		if getdate(self.token_date) != today:
			frappe.throw(_("Token can only be redeemed on its assigned date ({0})").format(self.token_date))
		
		self.status = "Redeemed"
		self.redeemed_at = now_datetime()
		self.redeemed_by = frappe.session.user
		self.save(ignore_permissions=True)
		
		return {
			"success": True,
			"message": _("Token redeemed successfully!"),
			"token_code": self.token_code,
			"employee": self.employee_name
		}


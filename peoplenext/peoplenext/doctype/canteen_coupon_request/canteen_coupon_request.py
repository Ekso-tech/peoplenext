# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now, now_datetime
import secrets
import string


class CanteenCouponRequest(Document):
	def validate(self):
		self.validate_eligibility()
		if not self.request_time:
			self.request_time = now_datetime().time()
	
	def validate_eligibility(self):
		"""Validate employee eligibility for coupon"""
		if not self.employee:
			return
		
		# Check if employee has already consumed subsidized quota for the day
		if self.coupon_type == "Subsidized":
			existing_subsidized = frappe.db.count(
				"Canteen Coupon",
				filters={
					"employee": self.employee,
					"coupon_type": "Subsidized",
					"date": self.request_date,
					"status": ["in", ["Issued", "Redeemed"]]
				}
			)
			
			# Get configuration for daily subsidized limit
			config = frappe.get_single("Configuration")
			daily_limit = getattr(config, "daily_subsidized_limit", 1)
			
			if existing_subsidized >= daily_limit:
				frappe.throw(_("Employee has already consumed the daily subsidized quota for {0}").format(self.request_date))
	
	def on_submit(self):
		"""Issue coupon when request is submitted"""
		if self.status == "Pending":
			self.issue_coupon()
	
	def issue_coupon(self):
		"""Create and issue a coupon"""
		# Generate unique coupon code
		coupon_code = self.generate_coupon_code()
		
		# Create coupon record
		coupon = frappe.get_doc({
			"doctype": "Canteen Coupon",
			"employee": self.employee,
			"employee_name": self.employee_name,
			"department": self.department,
			"company": self.company,
			"coupon_type": self.coupon_type,
			"food_item": self.food_item,
			"date": self.request_date,
			"coupon_code": coupon_code,
			"status": "Issued",
			"issued_at": now_datetime(),
			"issued_by": frappe.session.user,
			"coupon_request": self.name
		})
		coupon.insert(ignore_permissions=True)
		
		# Update request
		self.status = "Issued"
		self.coupon_code = coupon_code
		self.coupon_issued = coupon.name
		self.verified_by = frappe.session.user
		self.verified_at = now_datetime()
		self.save(ignore_permissions=True)
		
		return coupon
	
	def generate_coupon_code(self):
		"""Generate a unique coupon code (numeric or alphanumeric)"""
		# Generate 8-digit numeric code
		code = ''.join(secrets.choice(string.digits) for _ in range(8))
		
		# Ensure uniqueness
		while frappe.db.exists("Canteen Coupon", {"coupon_code": code}):
			code = ''.join(secrets.choice(string.digits) for _ in range(8))
		
		return code


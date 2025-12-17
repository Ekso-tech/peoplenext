# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime, getdate, add_days
import secrets
import string


class CouponTokenBooking(Document):
	def validate(self):
		self.validate_date_range()
		self.validate_eligibility()
		if not self.request_time:
			self.request_time = now_datetime().time()
		if not self.request_date:
			self.request_date = getdate()
	
	def validate_date_range(self):
		"""Validate that start_date <= end_date"""
		if self.start_date and self.end_date:
			if getdate(self.start_date) > getdate(self.end_date):
				frappe.throw(_("Start Date cannot be after End Date"))
			
			# Validate dates are not in the past
			today = getdate()
			if getdate(self.start_date) < today:
				frappe.throw(_("Start Date cannot be in the past"))
	
	def validate_eligibility(self):
		"""Validate employee eligibility for coupon tokens"""
		if not self.employee:
			return
		
		# Only validate eligibility when booking is being created (status is Pending or None)
		# Skip validation when status is Issued (tokens already issued) or Cancelled
		if self.status and self.status not in ["Pending", None]:
			return
		
		# Check if employee has already consumed subsidized quota for any date in range
		if self.coupon_type == "Subsidized" and self.start_date and self.end_date:
			start = getdate(self.start_date)
			end = getdate(self.end_date)
			
			# Check each date in the range
			current_date = start
			while current_date <= end:
				# Count existing subsidized tokens for this employee and date
				# Exclude tokens from this booking if it already exists
				token_filters = {
					"employee": self.employee,
					"coupon_type": "Subsidized",
					"token_date": current_date,
					"status": ["in", ["Issued", "Redeemed"]]
				}
				
				# If this booking already exists, exclude its tokens from the count
				if self.name and frappe.db.exists("Coupon Token Booking", self.name):
					existing_tokens_from_this_booking = frappe.get_all(
						"Coupon Token",
						filters={"token_booking": self.name},
						pluck="name"
					)
					if existing_tokens_from_this_booking:
						token_filters["name"] = ["not in", existing_tokens_from_this_booking]
				
				existing_subsidized = frappe.db.count("Coupon Token", filters=token_filters)
				
				# Also check old coupon system
				existing_old_coupons = frappe.db.count(
					"Canteen Coupon",
					filters={
						"employee": self.employee,
						"coupon_type": "Subsidized",
						"date": current_date,
						"status": ["in", ["Issued", "Redeemed"]]
					}
				)
				
				# Get configuration for daily subsidized limit
				daily_limit = 1  # Default limit
				try:
					config = frappe.get_single("Configuration")
					limit_value = getattr(config, "daily_subsidized_limit", None)
					if limit_value is not None:
						daily_limit = int(limit_value)
				except Exception:
					# If Configuration doesn't exist or has issues, use default
					pass
				
				if existing_subsidized + existing_old_coupons >= daily_limit:
					frappe.throw(_("Employee has already consumed the daily subsidized quota for {0}").format(current_date))
				
				current_date = add_days(current_date, 1)
	
	def on_submit(self):
		"""Issue tokens when request is submitted"""
		if self.status == "Pending":
			self.issue_tokens()
	
	def issue_tokens(self):
		"""Create and issue tokens for the date range"""
		if not self.start_date or not self.end_date:
			frappe.throw(_("Start Date and End Date are required"))
		
		# Check if already issued
		if self.status == "Issued" and self.token_number:
			frappe.throw(_("Tokens have already been issued for this booking. Token Number: {0}").format(self.token_number))
		
		# Generate main token number
		token_number = self.generate_token_number()
		
		# Create individual tokens for each date in the range
		start = getdate(self.start_date)
		end = getdate(self.end_date)
		current_date = start
		tokens_created = []
		
		while current_date <= end:
			# Generate unique token code for this date
			token_code = self.generate_token_code()
			
			# Create token record
			token = frappe.get_doc({
				"doctype": "Coupon Token",
				"employee": self.employee,
				"employee_name": self.employee_name,
				"department": self.department,
				"company": self.company,
				"coupon_type": self.coupon_type,
				"token_date": current_date,
				"token_number": token_number,
				"token_code": token_code,
				"status": "Issued",
				"issued_at": now_datetime(),
				"issued_by": frappe.session.user,
				"token_booking": self.name
			})
			token.insert(ignore_permissions=True)
			tokens_created.append(token.name)
			
			current_date = add_days(current_date, 1)
		
		# Update booking
		self.status = "Issued"
		self.token_number = token_number
		self.tokens_issued = len(tokens_created)
		self.verified_by = frappe.session.user
		self.verified_at = now_datetime()
		self.save(ignore_permissions=True)
		
		return tokens_created
	
	def generate_token_number(self):
		"""Generate a unique main token number for the date range"""
		# Generate 6-digit numeric code
		number = ''.join(secrets.choice(string.digits) for _ in range(6))
		
		# Ensure uniqueness
		while frappe.db.exists("Coupon Token Booking", {"token_number": number}):
			number = ''.join(secrets.choice(string.digits) for _ in range(6))
		
		return number
	
	def generate_token_code(self):
		"""Generate a unique token code for individual date"""
		# Generate 8-digit numeric code
		code = ''.join(secrets.choice(string.digits) for _ in range(8))
		
		# Ensure uniqueness
		while frappe.db.exists("Coupon Token", {"token_code": code}):
			code = ''.join(secrets.choice(string.digits) for _ in range(8))
		
		return code


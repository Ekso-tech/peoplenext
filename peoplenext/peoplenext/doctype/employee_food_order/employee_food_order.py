# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class EmployeeFoodOrder(Document):
	def validate(self):
		if self.is_new():
			self.booked_at = now_datetime()
			self.booked_by = frappe.session.user
	
	def before_update(self):
		# Track cancellation
		if self.status == "Cancelled" and not self.cancelled_at:
			self.cancelled_at = now_datetime()
			self.cancelled_by = frappe.session.user
			self.check_late_cancellation()
	
	def check_late_cancellation(self):
		"""Check if cancellation is after cutoff time"""
		if not self.date or not self.cancelled_at:
			return
		
		try:
			config = frappe.get_single("Configuration")
			cutoff_hours = getattr(config, "booking_cutoff_hours", 2)
			lunch_time = getattr(config, "lunch_time", "12:00")
			
			# Get mealtime for the date
			from datetime import datetime, timedelta
			from frappe.utils import get_datetime
			
			# Parse lunch time
			if isinstance(lunch_time, str):
				time_parts = lunch_time.split(":")
				lunch_time_obj = datetime.strptime(lunch_time, "%H:%M:%S").time() if len(time_parts) == 3 else datetime.strptime(lunch_time, "%H:%M").time()
			else:
				lunch_time_obj = lunch_time
			
			meal_datetime = datetime.combine(self.date, lunch_time_obj)
			cutoff_datetime = meal_datetime - timedelta(hours=cutoff_hours)
			
			cancelled_dt = get_datetime(self.cancelled_at) if isinstance(self.cancelled_at, str) else self.cancelled_at
			
			if cancelled_dt > cutoff_datetime:
				self.is_late_cancellation = 1
		except Exception as e:
			frappe.log_error(f"Error checking late cancellation: {str(e)}", "Late Cancellation Check")

def on_doctype_update():
	frappe.db.add_index("Employee Food Order", ["employee", "date", "status"])
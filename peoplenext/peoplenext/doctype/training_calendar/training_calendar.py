# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today, getdate


class TrainingCalendar(Document):
	def validate(self):
		self.validate_year()
		self.calculate_totals()
		self.set_prepared_by()
	
	def validate_year(self):
		"""Validate that year is reasonable"""
		current_year = getdate().year
		if self.year and (self.year < current_year - 1 or self.year > current_year + 5):
			frappe.throw(_("Year should be between {0} and {1}").format(current_year - 1, current_year + 5))
	
	def calculate_totals(self):
		"""Calculate total trainings, participants, and duration"""
		self.total_trainings = len(self.monthly_schedule) if self.monthly_schedule else 0
		
		total_participants = 0
		total_duration = 0
		
		if self.monthly_schedule:
			for item in self.monthly_schedule:
				# Safely convert to int (handle string values from forms)
				try:
					participants = int(item.expected_participants) if item.expected_participants else 0
				except (ValueError, TypeError):
					participants = 0
				
				try:
					duration = int(item.duration_days) if item.duration_days else 0
				except (ValueError, TypeError):
					duration = 0
				
				total_participants += participants
				total_duration += duration
		
		self.total_participants = total_participants
		self.total_duration_days = total_duration
	
	def set_prepared_by(self):
		"""Set prepared by and date if not set"""
		if not self.prepared_by:
			self.prepared_by = frappe.session.user
		if not self.prepared_date:
			self.prepared_date = today()
	
	def on_submit(self):
		"""Validate before finalizing"""
		if self.status == "Finalized":
			if not self.monthly_schedule or len(self.monthly_schedule) == 0:
				frappe.throw(_("Cannot finalize calendar without any training schedule"))
			
			# Check for duplicate months
			months = [item.month for item in self.monthly_schedule if item.month]
			if len(months) != len(set(months)):
				frappe.throw(_("Duplicate months found in the schedule. Please ensure each month has unique entries."))


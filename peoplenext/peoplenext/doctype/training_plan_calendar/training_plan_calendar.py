# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, get_first_day, get_last_day
from calendar import month_name


class TrainingPlanCalendar(Document):
	def validate(self):
		self.validate_month_year()
		self.set_dates()
		self.calculate_totals()
		self.set_prepared_by()
	
	def validate_month_year(self):
		"""Validate that month and year are reasonable"""
		current_year = getdate().year
		if self.plan_year and (self.plan_year < current_year - 1 or self.plan_year > current_year + 5):
			frappe.throw(_("Plan Year should be between {0} and {1}").format(current_year - 1, current_year + 5))
	
	def set_dates(self):
		"""Set from_date and to_date based on month and year"""
		if self.plan_month and self.plan_year:
			try:
				month_list = [None] + list(month_name)[1:]  # month_name[0] is empty, so we add None
				month_index = month_list.index(self.plan_month) if self.plan_month in month_list else None
				if month_index:
					self.from_date = get_first_day(f"{self.plan_year}-{month_index:02d}-01")
					self.to_date = get_last_day(f"{self.plan_year}-{month_index:02d}-01")
			except Exception:
				pass
	
	def calculate_totals(self):
		"""Calculate total topics, participants, and duration"""
		self.total_topics = len(self.training_topics) if self.training_topics else 0
		
		total_participants = 0
		total_duration = 0
		
		if self.training_topics:
			for item in self.training_topics:
				total_participants += item.expected_participants or 0
				total_duration += item.duration_days or 0
		
		self.total_expected_participants = total_participants
		self.total_duration_days = total_duration
	
	def set_prepared_by(self):
		"""Set prepared by and date if not set"""
		if not self.prepared_by:
			self.prepared_by = frappe.session.user
		if not self.prepared_date:
			self.prepared_date = getdate()
	
	def on_submit(self):
		"""Validate before finalizing"""
		if self.status == "Finalized":
			if not self.training_topics or len(self.training_topics) == 0:
				frappe.throw(_("Cannot finalize calendar without any training topics"))


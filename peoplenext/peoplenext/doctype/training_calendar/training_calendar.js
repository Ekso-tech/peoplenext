// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on('Training Calendar', {
	refresh: function(frm) {
		// Add custom button to view calendar
		if (frm.doc.year) {
			frm.add_custom_button(__('View Calendar'), function() {
				window.open('/training-calendar-view?year=' + frm.doc.year, '_blank');
			});
		}
	},
	
	year: function(frm) {
		// Auto-calculate totals when year changes
		frm.trigger('calculate_totals');
	},
	
	monthly_schedule: {
		calculate_totals: function(frm) {
			// Recalculate totals when schedule changes
			frm.trigger('calculate_totals');
		}
	},
	
	calculate_totals: function(frm) {
		// Calculate totals
		let total_trainings = frm.doc.monthly_schedule ? frm.doc.monthly_schedule.length : 0;
		let total_participants = 0;
		let total_duration = 0;
		
		if (frm.doc.monthly_schedule) {
			frm.doc.monthly_schedule.forEach(function(item) {
				total_participants += item.expected_participants || 0;
				total_duration += item.duration_days || 0;
			});
		}
		
		frm.set_value('total_trainings', total_trainings);
		frm.set_value('total_participants', total_participants);
		frm.set_value('total_duration_days', total_duration);
	}
});


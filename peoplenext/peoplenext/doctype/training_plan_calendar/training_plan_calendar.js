// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on('Training Plan Calendar', {
	refresh: function(frm) {
		// Add custom button to view calendar
		if (frm.doc.plan_month && frm.doc.plan_year) {
			frm.add_custom_button(__('View Calendar'), function() {
				window.open('/training-plan-calendar-view?month=' + frm.doc.plan_month + '&year=' + frm.doc.plan_year, '_blank');
			});
		}
	},
	
	plan_month: function(frm) {
		if (frm.doc.plan_month && frm.doc.plan_year) {
			frm.trigger('set_dates');
			frm.trigger('calculate_totals');
		}
	},
	
	plan_year: function(frm) {
		if (frm.doc.plan_month && frm.doc.plan_year) {
			frm.trigger('set_dates');
			frm.trigger('calculate_totals');
		}
	},
	
	set_dates: function(frm) {
		// Set from_date and to_date based on month and year
		if (frm.doc.plan_month && frm.doc.plan_year) {
			let months = {
				"January": 1, "February": 2, "March": 3, "April": 4,
				"May": 5, "June": 6, "July": 7, "August": 8,
				"September": 9, "October": 10, "November": 11, "December": 12
			};
			
			let month_index = months[frm.doc.plan_month];
			if (month_index) {
				let year = frm.doc.plan_year;
				let from_date = new Date(year, month_index - 1, 1);
				let to_date = new Date(year, month_index, 0);
				
				frm.set_value("from_date", frappe.datetime.obj_to_str(from_date));
				frm.set_value("to_date", frappe.datetime.obj_to_str(to_date));
			}
		}
	},
	
	training_topics: {
		calculate_totals: function(frm) {
			// Recalculate totals when topics change
			frm.trigger('calculate_totals');
		}
	},
	
	calculate_totals: function(frm) {
		// Calculate totals
		let total_topics = frm.doc.training_topics ? frm.doc.training_topics.length : 0;
		let total_participants = 0;
		let total_duration = 0;
		
		if (frm.doc.training_topics) {
			frm.doc.training_topics.forEach(function(item) {
				total_participants += item.expected_participants || 0;
				total_duration += item.duration_days || 0;
			});
		}
		
		frm.set_value('total_topics', total_topics);
		frm.set_value('total_expected_participants', total_participants);
		frm.set_value('total_duration_days', total_duration);
	}
});


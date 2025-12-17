// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Training Effectiveness", {
	refresh(frm) {
		// Set color indicators
		frm.set_indicator_formatter('evaluation_status', function(doc) {
			let indicator = 'orange';
			if (doc.evaluation_status === 'Completed') {
				indicator = 'green';
			} else if (doc.evaluation_status === 'Overdue') {
				indicator = 'red';
			} else if (doc.evaluation_status === 'In Progress') {
				indicator = 'blue';
			}
			return indicator;
		});
		
		// Add rating summary
		if (frm.doc.manager_rating) {
			frm.dashboard.add_indicator(__('Manager Rating: {0}/5', [frm.doc.manager_rating]), 'blue');
		}
	},
	
	onload(frm) {
		if (frm.is_new() && frm.doc.training_event) {
			// Auto-set evaluation date to 3 months after training
			frappe.db.get_value("Training Event", frm.doc.training_event, "training_date").then(r => {
				if (r.message && r.message.training_date) {
					let training_date = new Date(r.message.training_date);
					let evaluation_date = new Date(training_date.setMonth(training_date.getMonth() + 3));
					frm.set_value("evaluation_date", frappe.datetime.obj_to_str(evaluation_date));
				}
			});
		}
	}
});


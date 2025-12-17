// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Training Feedback", {
	refresh(frm) {
		// Set color indicators
		frm.set_indicator_formatter('feedback_status', function(doc) {
			let indicator = 'orange';
			if (doc.feedback_status === 'Submitted') {
				indicator = 'green';
			} else if (doc.feedback_status === 'Overdue') {
				indicator = 'red';
			}
			return indicator;
		});
		
		// Add rating summary
		if (frm.doc.overall_rating) {
			frm.dashboard.add_indicator(__('Overall Rating: {0}/5', [frm.doc.overall_rating]), 'blue');
		}
	},
	
	onload(frm) {
		if (frm.is_new()) {
			// Get parameters from URL
			const urlParams = new URLSearchParams(window.location.search);
			const trainingEvent = urlParams.get('training_event');
			const employee = urlParams.get('employee');
			
			// Auto-populate from URL parameters if provided
			if (trainingEvent) {
				// Decode URL-encoded value
				let decodedEvent = decodeURIComponent(trainingEvent);
				// Handle '3D' encoding (URL-encoded '=')
				if (decodedEvent.startsWith('3D')) {
					decodedEvent = decodedEvent.substring(2);
				}
				decodedEvent = decodedEvent.replace(/3D/g, '=');
				frm.set_value("training_event", decodedEvent);
			}
			
			if (employee) {
				// Decode URL-encoded value
				let decodedEmployee = decodeURIComponent(employee);
				// Handle '3D' encoding (URL-encoded '=')
				if (decodedEmployee.startsWith('3D')) {
					decodedEmployee = decodedEmployee.substring(2);
				}
				decodedEmployee = decodedEmployee.replace(/3D/g, '=');
				frm.set_value("employee", decodedEmployee);
			} else {
				// Set current employee as default if not provided in URL
				frappe.call({
					method: "frappe.client.get_value",
					args: {
						doctype: "Employee",
						filters: {"user_id": frappe.session.user},
						fieldname: "name"
					},
					callback: function(r) {
						if (r.message && r.message.name) {
							frm.set_value("employee", r.message.name);
						}
					}
				});
			}
		}
	}
});


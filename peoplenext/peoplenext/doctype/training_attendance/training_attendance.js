// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Training Attendance", {
	refresh(frm) {
		// Set color indicators
		frm.set_indicator_formatter('attendance_status', function(doc) {
			let indicator = 'orange';
			if (doc.attendance_status === 'Present') {
				indicator = 'green';
			} else if (doc.attendance_status === 'Absent') {
				indicator = 'red';
			} else if (doc.attendance_status === 'Partially Present') {
				indicator = 'yellow';
			} else if (doc.attendance_status === 'Late') {
				indicator = 'blue';
			}
			return indicator;
		});
	},
	
	check_in_time(frm) {
		calculate_actual_hours(frm);
	},
	
	check_out_time(frm) {
		calculate_actual_hours(frm);
	},
	
	training_event(frm) {
		if (frm.doc.training_event && frm.is_new()) {
			// Auto-set training_date to training_date from event if not set
			frappe.db.get_value("Training Event", frm.doc.training_event, ["training_date", "training_to_date"], function(r) {
				if (r.message && !frm.doc.training_date) {
					frm.set_value("training_date", r.message.training_date);
				}
			});
		}
	},
	
	onload(frm) {
		if (frm.is_new()) {
			frm.set_value("marked_by", frappe.session.user);
			frm.set_value("marked_date", frappe.datetime.get_today());
		}
	}
});

function calculate_actual_hours(frm) {
	if (frm.doc.check_in_time && frm.doc.check_out_time) {
		let check_in = new Date("1970-01-01 " + frm.doc.check_in_time);
		let check_out = new Date("1970-01-01 " + frm.doc.check_out_time);
		let actual_hours = (check_out - check_in) / (1000 * 60 * 60);
		frm.set_value("actual_hours_attended", actual_hours);
	}
}


// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Training Need", {
	refresh(frm) {
		// Add custom buttons
		if (frm.doc.status === "Pending HOD Approval" && !frm.doc.hod_approval) {
			frm.add_custom_button(__("Approve (HOD)"), function() {
				frappe.call({
					method: "peoplenext.peoplenext.doctype.training_need.training_need.approve_training_need",
					args: {
						docname: frm.doc.name,
						approval_type: "hod"
					},
					callback: function(r) {
						frm.reload_doc();
					}
				});
			});
		}
		
		if (frm.doc.status === "Pending HR Approval" && frm.doc.hod_approval && !frm.doc.hr_approval) {
			frm.add_custom_button(__("Approve (HR)"), function() {
				frappe.call({
					method: "peoplenext.peoplenext.doctype.training_need.training_need.approve_training_need",
					args: {
						docname: frm.doc.name,
						approval_type: "hr"
					},
					callback: function(r) {
						frm.reload_doc();
					}
				});
			});
		}
		
		if (frm.doc.status !== "Rejected" && frm.doc.status !== "Approved") {
			frm.add_custom_button(__("Reject"), function() {
				frappe.prompt("Reason for rejection", function(values) {
					frappe.call({
						method: "peoplenext.peoplenext.doctype.training_need.training_need.reject_training_need",
						args: {
							docname: frm.doc.name,
							reason: values.value
						},
						callback: function(r) {
							frm.reload_doc();
						}
					});
				});
			}, __("Actions"));
		}
		
		// Set color indicators
		frm.set_indicator_formatter('status', function(doc) {
			let indicator = 'orange';
			if (doc.status === 'Approved') {
				indicator = 'green';
			} else if (doc.status === 'Rejected') {
				indicator = 'red';
			} else if (doc.status === 'Completed') {
				indicator = 'blue';
			}
			return indicator;
		});
	},
	
	employee(frm) {
		if (frm.doc.employee) {
			frappe.db.get_value("Employee", frm.doc.employee, ["employee_name", "department", "designation"], function(r) {
				frm.set_value("employee_name", r.employee_name);
				frm.set_value("department", r.department);
				frm.set_value("designation", r.designation);
			});
		}
	},
	
	onload(frm) {
		if (frm.is_new()) {
			frm.set_value("identified_by", frappe.session.user);
			frm.set_value("need_identified_date", frappe.datetime.get_today());
		}
	}
});


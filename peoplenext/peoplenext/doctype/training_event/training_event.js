// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Training Event", {
	refresh(frm) {
		// Add custom buttons based on status
		if (frm.doc.docstatus === 0) {
			// Draft status buttons
			if (!frm.doc.hr_approval) {
				frm.add_custom_button(__("Approve (HR)"), function() {
					approve_event(frm, "hr");
				}, __("Approvals"));
			}
			
			if (frm.doc.hr_approval && !frm.doc.wtd_approval) {
				frm.add_custom_button(__("Approve (WTD)"), function() {
					approve_event(frm, "wtd");
				}, __("Approvals"));
			}
			
			if (frm.doc.hr_approval && frm.doc.wtd_approval && !frm.doc.vpca_approval) {
				frm.add_custom_button(__("Approve (VPCA)"), function() {
					approve_event(frm, "vpca");
				}, __("Approvals"));
			}
		}
		
		if (frm.doc.docstatus === 1) {
			// Submitted status buttons - show attendance buttons for all active statuses
			if (frm.doc.status === "Scheduled" || frm.doc.status === "Communicated" || frm.doc.status === "In Progress" || frm.doc.status === "Completed") {
				frm.add_custom_button(__("Mark Bulk Attendance"), function() {
					show_bulk_attendance_dialog(frm);
				}, __("Attendance"));
				
				frm.add_custom_button(__("View Attendance Summary"), function() {
					view_attendance_summary(frm);
				}, __("Attendance"));
				
				frm.add_custom_button(__("View Date-wise Attendance"), function() {
					open_attendance_view_page(frm);
				}, __("Attendance"));
			}
			
			if (frm.doc.status === "Communicated" || frm.doc.status === "In Progress") {
				frm.add_custom_button(__("Complete Training"), function() {
					complete_training(frm);
				});
			}
			
			if (frm.doc.status === "Completed") {
				frm.add_custom_button(__("View Pending Feedback"), function() {
					view_pending_feedback(frm);
				}, __("Actions"));
				
				frm.add_custom_button(__("Generate Report"), function() {
					generate_training_report(frm);
				}, __("Actions"));
				
				frm.add_custom_button(__("Create Effectiveness Evaluations"), function() {
					create_effectiveness_evaluations(frm);
				}, __("Actions"));
			}
		}
		
		// Set color indicators
		frm.set_indicator_formatter('status', function(doc) {
			let indicator = 'orange';
			if (doc.status === 'Completed') {
				indicator = 'green';
			} else if (doc.status === 'Cancelled') {
				indicator = 'red';
			} else if (doc.status === 'In Progress') {
				indicator = 'blue';
			} else if (doc.status === 'Communicated') {
				indicator = 'yellow';
			}
			return indicator;
		});
		
		// Add indicator for approval status
		if (frm.doc.hr_approval && frm.doc.wtd_approval && frm.doc.vpca_approval) {
			frm.dashboard.add_indicator(__('All Approvals Received'), 'green');
		} else {
			frm.dashboard.add_indicator(__('Pending Approvals'), 'orange');
		}
		
		// Show consolidated training needs info
		if (frm.doc.consolidated_training_needs) {
			let need_count = frm.doc.consolidated_training_needs.split(",").length;
			frm.dashboard.add_indicator(__('Consolidated Training: {0} needs combined', [need_count]), 'blue');
			
			// Add button to view consolidated needs
			frm.add_custom_button(__("View Consolidated Needs"), function() {
				view_consolidated_needs(frm);
			}, __("Info"));
		}
	},
	
	training_date(frm) {
		// Auto-set training_to_date if not set
		if (frm.doc.training_date && !frm.doc.training_to_date) {
			frm.set_value("training_to_date", frm.doc.training_date);
		}
		calculate_duration(frm);
	},
	
	training_to_date(frm) {
		calculate_duration(frm);
	},
	
	training_time_from(frm) {
		calculate_duration(frm);
	},
	
	training_time_to(frm) {
		calculate_duration(frm);
	},
	
	trainer_cost(frm) {
		calculate_total_cost(frm);
	},
	
	material_cost(frm) {
		calculate_total_cost(frm);
	},
	
	travel_cost(frm) {
		calculate_total_cost(frm);
	},
	
	accommodation_cost(frm) {
		calculate_total_cost(frm);
	},
	
	food_cost(frm) {
		calculate_total_cost(frm);
	},
	
	other_cost(frm) {
		calculate_total_cost(frm);
	},
	
	training_need(frm) {
		if (frm.doc.training_need) {
			frappe.db.get_doc("Training Need", frm.doc.training_need).then(doc => {
				frm.set_value("training_topic", doc.training_topic);
				frm.set_value("training_description", doc.training_description);
				frm.set_value("training_category", doc.training_category);
				frm.set_value("department", doc.department);
			});
		}
	},
	
	onload(frm) {
		// Auto-set training_to_date to training_date if not set (for new records)
		if (frm.is_new() && frm.doc.training_date && !frm.doc.training_to_date) {
			frm.set_value("training_to_date", frm.doc.training_date);
		}
	}
});

// Removed attendance_status handler since it's no longer in Training Event Employee

function calculate_duration(frm) {
	if (frm.doc.training_time_from && frm.doc.training_time_to && frm.doc.training_date) {
		// Calculate daily duration in hours
		let from_time = new Date("1970-01-01 " + frm.doc.training_time_from);
		let to_time = new Date("1970-01-01 " + frm.doc.training_time_to);
		let daily_duration = (to_time - from_time) / (1000 * 60 * 60);
		
		// Calculate number of days
		let number_of_days = 1;
		if (frm.doc.training_to_date) {
			let from_date = new Date(frm.doc.training_date);
			let to_date = new Date(frm.doc.training_to_date);
			// Calculate difference in days (including both start and end date)
			number_of_days = Math.floor((to_date - from_date) / (1000 * 60 * 60 * 24)) + 1;
		}
		
		// Total duration = daily duration × number of days
		let total_duration = daily_duration * number_of_days;
		frm.set_value("duration_hours", total_duration);
	}
}

function calculate_total_cost(frm) {
	let total = 0;
	total += flt(frm.doc.trainer_cost);
	total += flt(frm.doc.material_cost);
	total += flt(frm.doc.travel_cost);
	total += flt(frm.doc.accommodation_cost);
	total += flt(frm.doc.food_cost);
	total += flt(frm.doc.other_cost);
	frm.set_value("total_cost", total);
}

function show_bulk_attendance_dialog(frm) {
	// Show bulk attendance dialog without pre-selected date (uses first date by default)
	show_bulk_attendance_dialog_with_date(frm, null);
}

function load_attendance_for_date(frm, dialog, date) {
	// Get existing attendance for this date
	frappe.call({
		method: "peoplenext.peoplenext.doctype.training_attendance.training_attendance.get_attendance_by_date",
		args: {
			training_event: frm.doc.name,
			attendance_date: date
		},
		callback: function(r) {
			let existing_attendance = {};
			if (r.message) {
				r.message.forEach(function(att) {
					existing_attendance[att.employee] = att;
				});
			}
			
			// Build attendance table
			let html = "<div style='max-height: 400px; overflow-y: auto;'>";
			html += "<table class='table table-bordered table-sm'>";
			html += "<thead><tr>";
			html += "<th style='width: 5%;'><input type='checkbox' id='select_all' /></th>";
			html += "<th>Employee</th><th>Name</th><th>Department</th>";
			html += "<th>Status</th><th>Check-in</th><th>Check-out</th><th>Remarks</th>";
			html += "</tr></thead><tbody>";
			
			frm.doc.participants.forEach(function(participant) {
				let existing = existing_attendance[participant.employee];
				let status = existing ? existing.attendance_status : "Not Marked";
				let check_in = existing ? existing.check_in_time || "" : "";
				let check_out = existing ? existing.check_out_time || "" : "";
				let remarks = existing ? existing.attendance_remarks || "" : "";
				
				html += `<tr data-employee="${participant.employee}">`;
				html += `<td><input type="checkbox" class="emp-checkbox" ${status === "Present" ? "checked" : ""} /></td>`;
				html += `<td>${participant.employee}</td>`;
				html += `<td>${participant.employee_name || ''}</td>`;
				html += `<td>${participant.department || ''}</td>`;
				html += `<td>
					<select class="form-control attendance-status" style="width: 120px;">
						<option value="Present" ${status === "Present" ? "selected" : ""}>Present</option>
						<option value="Absent" ${status === "Absent" ? "selected" : ""}>Absent</option>
						<option value="Partially Present" ${status === "Partially Present" ? "selected" : ""}>Partially Present</option>
						<option value="Late" ${status === "Late" ? "selected" : ""}>Late</option>
						<option value="Not Marked" ${status === "Not Marked" ? "selected" : ""}>Not Marked</option>
					</select>
				</td>`;
				html += `<td><input type="time" class="form-control check-in-time" value="${check_in}" style="width: 100px;" /></td>`;
				html += `<td><input type="time" class="form-control check-out-time" value="${check_out}" style="width: 100px;" /></td>`;
				html += `<td><input type="text" class="form-control remarks" value="${remarks}" placeholder="Remarks" /></td>`;
				html += "</tr>";
			});
			
			html += "</tbody></table></div>";
			
			dialog.fields_dict.attendance_table.$wrapper.html(html);
			
			// Select all checkbox handler
			$("#select_all").on("change", function() {
				$(".emp-checkbox").prop("checked", $(this).prop("checked"));
			});
			
			// Auto-set status to Present when checkbox is checked
			$(".emp-checkbox").on("change", function() {
				let row = $(this).closest("tr");
				let statusSelect = row.find(".attendance-status");
				if ($(this).prop("checked")) {
					statusSelect.val("Present");
				}
			});
		}
	});
}

function save_bulk_attendance(frm, values) {
	let attendance_date = values.attendance_date;
	let attendance_data = [];
	
	$("tr[data-employee]").each(function() {
		let row = $(this);
		let employee = row.attr("data-employee");
		let status = row.find(".attendance-status").val();
		let check_in = row.find(".check-in-time").val();
		let check_out = row.find(".check-out-time").val();
		let remarks = row.find(".remarks").val();
		
		attendance_data.push({
			employee: employee,
			attendance_status: status,
			check_in_time: check_in,
			check_out_time: check_out,
			remarks: remarks
		});
	});
	
	frappe.call({
		method: "peoplenext.peoplenext.doctype.training_attendance.training_attendance.mark_bulk_attendance",
		args: {
			training_event: frm.doc.name,
			attendance_date: attendance_date,
			attendance_data: attendance_data
		},
		callback: function(r) {
			frm.reload_doc();
		}
	});
}

function view_attendance_summary(frm) {
	frappe.call({
		method: "peoplenext.peoplenext.doctype.training_event.training_event.get_attendance_summary_by_date",
		args: {
			docname: frm.doc.name
		},
		callback: function(r) {
			if (r.message && r.message.length > 0) {
				let d = new frappe.ui.Dialog({
					title: __("Attendance Summary by Date"),
					fields: [
						{
							fieldname: "summary_table",
							fieldtype: "HTML"
						}
					]
				});
				
				let html = "<table class='table table-bordered'>";
				html += "<thead><tr><th>Date</th><th>Total</th><th>Present</th><th>Absent</th><th>Not Marked</th><th>Attendance %</th><th>Action</th></tr></thead><tbody>";
				
				r.message.forEach(function(summary) {
					let color = "green";
					if (summary.attendance_percentage < 50) color = "red";
					else if (summary.attendance_percentage < 75) color = "orange";
					
					let date_str = summary.date_obj || summary.date;
					
					html += `<tr>
						<td><strong>${summary.date}</strong></td>
						<td>${summary.total}</td>
						<td><span class="badge badge-success">${summary.present}</span></td>
						<td><span class="badge badge-danger">${summary.absent}</span></td>
						<td><span class="badge badge-secondary">${summary.not_marked}</span></td>
						<td><span style="color: ${color};">${summary.attendance_percentage.toFixed(1)}%</span></td>
						<td><button class="btn btn-xs btn-primary" onclick="mark_attendance_for_date('${frm.doc.name}', '${date_str}')">Mark Attendance</button></td>
					</tr>`;
				});
				
				html += "</tbody></table>";
				d.fields_dict.summary_table.$wrapper.html(html);
				d.show();
			} else {
				frappe.msgprint(__("No attendance records found"));
			}
		}
	});
}

function open_attendance_view_page(frm) {
	// Open the custom attendance view page
	// This is a website page (extends templates/web.html), so use direct URL
	let url = `/training-attendance-view?training_event=${encodeURIComponent(frm.doc.name)}`;
	// Use frappe.urllib.get_full_url to get absolute URL
	let full_url = frappe.urllib.get_full_url(url);
	window.open(full_url, '_blank');
}

window.mark_attendance_for_date = function(training_event, date) {
	// Open the training event and show bulk attendance dialog with specific date
	if (cur_frm && cur_frm.doc.name === training_event) {
		// Already on the same form - show dialog with date pre-selected
		show_bulk_attendance_dialog_with_date(cur_frm, date);
	} else {
		// Navigate to the form first
		frappe.set_route("Form", "Training Event", training_event);
		setTimeout(function() {
			let frm = cur_frm;
			if (frm && frm.doc.name === training_event) {
				show_bulk_attendance_dialog_with_date(frm, date);
			}
		}, 1000);
	}
}

function show_bulk_attendance_dialog_with_date(frm, selected_date) {
	// Get training dates
	frappe.call({
		method: "peoplenext.peoplenext.doctype.training_attendance.training_attendance.get_training_dates",
		args: {
			training_event: frm.doc.name
		},
		callback: function(r) {
			if (r.message && r.message.length > 0) {
				// Use the provided date or default to first date
				let first_date = selected_date || (r.message[0].date_obj || r.message[0].date);
				
				let d = new frappe.ui.Dialog({
					title: __("Mark Bulk Attendance"),
					fields: [
						{
							fieldname: "attendance_date",
							fieldtype: "Date",
							label: __("Select Date"),
							reqd: 1,
							default: first_date
						},
						{
							fieldname: "attendance_table",
							fieldtype: "HTML"
						}
					],
					primary_action_label: __("Save Attendance"),
					primary_action(values) {
						save_bulk_attendance(frm, values);
						d.hide();
					}
				});
				
				// Load attendance for selected date
				load_attendance_for_date(frm, d, first_date);
				
				// Update table when date changes
				d.fields_dict.attendance_date.$input.on("change", function() {
					let new_date = d.get_value("attendance_date");
					load_attendance_for_date(frm, d, new_date);
				});
				
				d.show();
			}
		}
	});
}

function approve_event(frm, approval_type) {
	frappe.call({
		method: "peoplenext.peoplenext.doctype.training_event.training_event.approve_training_event",
		args: {
			docname: frm.doc.name,
			approval_type: approval_type
		},
		callback: function(r) {
			frm.reload_doc();
		}
	});
}

// mark_attendance function removed - using bulk attendance marking instead

function complete_training(frm) {
	frappe.confirm(
		__('Are you sure you want to mark this training as completed? This will send feedback requests to all participants.'),
		function() {
			frappe.call({
				method: "peoplenext.peoplenext.doctype.training_event.training_event.complete_training",
				args: {
					docname: frm.doc.name
				},
				callback: function(r) {
					frm.reload_doc();
				}
			});
		}
	);
}

function view_pending_feedback(frm) {
	frappe.call({
		method: "peoplenext.peoplenext.doctype.training_event.training_event.get_pending_feedback_participants",
		args: {
			docname: frm.doc.name
		},
		callback: function(r) {
			if (r.message && r.message.length > 0) {
				let d = new frappe.ui.Dialog({
					title: __("Pending Feedback"),
					fields: [
						{
							fieldname: "pending_list",
							fieldtype: "HTML"
						}
					]
				});
				
				let html = "<table class='table table-bordered'>";
				html += "<thead><tr><th>Employee</th><th>Name</th><th>Department</th></tr></thead><tbody>";
				r.message.forEach(function(emp) {
					html += `<tr><td>${emp.employee}</td><td>${emp.employee_name}</td><td>${emp.department || ''}</td></tr>`;
				});
				html += "</tbody></table>";
				
				d.fields_dict.pending_list.$wrapper.html(html);
				d.show();
			} else {
				frappe.msgprint(__("All participants have submitted feedback"));
			}
		}
	});
}

function generate_training_report(frm) {
	frappe.set_route("query-report", "Training Event Report", {
		"training_event": frm.doc.name
	});
}

function view_consolidated_needs(frm) {
	frappe.call({
		method: "peoplenext.peoplenext.doctype.training_event.training_event.get_consolidated_training_needs_info",
		args: {
			docname: frm.doc.name
		},
		callback: function(r) {
			if (r.message && r.message.is_consolidated) {
				let d = new frappe.ui.Dialog({
					title: __("Consolidated Training Needs ({0} needs)", [r.message.total_needs]),
					fields: [
						{
							fieldname: "needs_list",
							fieldtype: "HTML"
						}
					]
				});
				
				let html = "<div class='alert alert-info'>";
				html += __("This training event consolidates {0} training needs on the topic '{1}'", [
					r.message.total_needs,
					frm.doc.training_topic
				]);
				html += "</div>";
				html += "<table class='table table-bordered'>";
				html += "<thead><tr><th>Training Need ID</th><th>Employee</th><th>Employee Name</th><th>Department</th><th>Priority</th><th>Status</th></tr></thead><tbody>";
				
				r.message.needs.forEach(function(need) {
					html += `<tr>
						<td><a href="/app/training-need/${need.name}">${need.name}</a></td>
						<td>${need.employee || ''}</td>
						<td>${need.employee_name || ''}</td>
						<td>${need.department || ''}</td>
						<td><span class="badge badge-secondary">${need.priority || ''}</span></td>
						<td><span class="badge badge-info">${need.status || ''}</span></td>
					</tr>`;
				});
				
				html += "</tbody></table>";
				d.fields_dict.needs_list.$wrapper.html(html);
				d.show();
			}
		}
	});
}

function create_effectiveness_evaluations(frm) {
	frappe.confirm(
		__('This will create effectiveness evaluation records for all participants who attended this training and send email alerts to their reporting managers. Continue?'),
		function() {
			frappe.call({
				method: "peoplenext.peoplenext.doctype.training_event.training_event.create_effectiveness_for_event",
				args: {
					docname: frm.doc.name
				},
				callback: function(r) {
					if (r.message) {
						let message = __("Effectiveness evaluations created: {0}", [r.message.evaluations_created || 0]);
						if (r.message.evaluations_skipped > 0) {
							message += __(". Skipped: {0} (already exist)", [r.message.evaluations_skipped]);
						}
						if (r.message.emails_sent > 0) {
							message += __(". Emails sent to managers: {0}", [r.message.emails_sent]);
						}
						if (r.message.emails_failed > 0) {
							message += __(". Email failures: {0}", [r.message.emails_failed]);
						}
						
						frappe.msgprint({
							title: __("Success"),
							message: message,
							indicator: "green"
						});
					}
				}
			});
		}
	);
}


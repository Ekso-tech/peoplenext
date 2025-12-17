// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Training Plan", {
	refresh(frm) {
		// Hide workflow action buttons when status is Pending Approval (we use custom buttons instead)
		if (frm.doc.status === "Pending Approval") {
			// Clear workflow actions after they're loaded
			// Use a slightly longer delay to ensure workflow actions are added first
			setTimeout(function() {
				// Clear all action menu items (workflow will add them, we remove them)
				if (frm.page && frm.page.clear_actions_menu) {
					frm.page.clear_actions_menu();
				}
				// Also hide any workflow action buttons that might be in the form
				$('.workflow-action, [data-action*="workflow"], .btn-workflow').hide();
			}, 300);
		}
		
		// Add custom buttons
		if (frm.doc.status === "Draft" || frm.doc.status === "Pending Approval") {
			if (frm.doc.training_plan_calendar) {
				frm.add_custom_button(__("Select Topics & Participants"), function() {
					show_topic_participant_selection(frm);
				}, __("Get Items"));
			}
		}
		
		// Add button to submit for approval when status is Draft
		if (frm.doc.status === "Draft" && !frm.is_new()) {
			frm.add_custom_button(__("Submit for Approval"), function() {
				// Function to submit for approval
				const submitForApproval = function() {
					// Check if workflow is active
					frappe.call({
						method: "frappe.client.get_value",
						args: {
							doctype: "Workflow",
							filters: {
								document_type: "Training Plan",
								is_active: 1
							},
							fieldname: "name"
						},
						callback: function(r) {
							if (r.message && r.message.name) {
								// Workflow exists, apply workflow action
								frappe.dom.freeze();
								frappe.xcall("frappe.model.workflow.apply_workflow", {
									doc: frm.doc,
									action: "Submit for Approval"
								}).then(function(doc) {
									if (doc) {
										frappe.model.sync(doc);
										frm.reload_doc();
									}
								}).finally(function() {
									frappe.dom.unfreeze();
								});
							} else {
								// No workflow, directly update status
								frm.set_value("status", "Pending Approval");
								frm.save().then(function() {
									frappe.show_alert({
										message: __("Training plan submitted for approval"),
										indicator: 'green'
									}, 3);
								});
							}
						}
					});
				};
				
				// Check if document has unsaved changes
				if (frm.is_dirty()) {
					// Save first if there are changes
					frm.save().then(function() {
						submitForApproval();
					});
				} else {
					// No changes, proceed directly
					submitForApproval();
				}
			}, __("Actions"));
		}
		
		// Add button to view calendar
		if (frm.doc.training_plan_calendar) {
			frm.add_custom_button(__("View Calendar"), function() {
				frappe.set_route('training-plan-calendar-view', frm.doc.plan_month, frm.doc.plan_year);
			});
		}
		
		// Check if workflow is active - if so, workflow actions will be shown automatically
		// But we still provide custom buttons for better UX with remarks
		// Check if user has HR Manager role (workflow will also enforce this)
		const user_roles = frappe.boot?.user?.roles || frappe.user?.roles || [];
		const has_hr_role = user_roles.includes("HR Manager") || user_roles.includes("System Manager");
		
		if (frm.doc.status === "Pending Approval" && !frm.doc.head_hr_approval && has_hr_role) {
			// Add custom approve button with remarks support
			frm.add_custom_button(__("Approve Plan"), function() {
				// Show dialog for optional remarks
				let d = new frappe.ui.Dialog({
					title: __("Approve Training Plan"),
					fields: [
						{
							fieldname: "remarks",
							fieldtype: "Small Text",
							label: __("Remarks (Optional)"),
							description: __("Add any comments or notes for this approval")
						}
					],
					primary_action_label: __("Approve"),
					primary_action(values) {
						frappe.call({
							method: "peoplenext.peoplenext.doctype.training_plan.training_plan.approve_training_plan",
							args: {
								docname: frm.doc.name,
								remarks: values.remarks || null
							},
							callback: function(r) {
								d.hide();
								frm.reload_doc();
							}
						});
					}
				});
				d.show();
			}, __("Actions"));
			
			// Add custom request correction button with remarks support
			frm.add_custom_button(__("Request Correction"), function() {
				// Show dialog for review/remarks (required)
				let d = new frappe.ui.Dialog({
					title: __("Request Correction for Training Plan"),
					fields: [
						{
							fieldname: "review",
							fieldtype: "Small Text",
							label: __("Correction Remarks"),
							reqd: 1,
							description: __("Please provide feedback on what needs to be corrected in the training plan")
						}
					],
					primary_action_label: __("Request Correction"),
					primary_action(values) {
						if (!values.review || !values.review.trim()) {
							frappe.msgprint({
								message: __("Please provide correction remarks before requesting modification"),
								indicator: "red"
							});
							return;
						}
						
						frappe.call({
							method: "peoplenext.peoplenext.doctype.training_plan.training_plan.send_for_modification",
							args: {
								docname: frm.doc.name,
								review: values.review
							},
							callback: function(r) {
								d.hide();
								frm.reload_doc();
							}
						});
					}
				});
				d.show();
			}, __("Actions"));
		}
		
		// Show resubmit button if status is Correction Required
		if (frm.doc.status === "Correction Required") {
			frm.add_custom_button(__("Submit for Approval"), function() {
				// Function to submit for approval
				const submitForApproval = function() {
					// Apply workflow action using the correct method
					frappe.dom.freeze();
					frappe.xcall("frappe.model.workflow.apply_workflow", {
						doc: frm.doc,
						action: "Submit for Approval"
					}).then(function(doc) {
						if (doc) {
							frappe.model.sync(doc);
							frm.refresh();
						}
					}).finally(function() {
						frappe.dom.unfreeze();
					});
				};
				
				// Check if document has unsaved changes
				if (frm.is_dirty()) {
					// Save first if there are changes
					frm.save().then(function() {
						submitForApproval();
					});
				} else {
					// No changes, proceed directly
					submitForApproval();
				}
			}, __("Actions"));
		}
		
		// Add button to create training events when plan is approved
		// Show button if status is Approved (whether submitted or not)
		if (frm.doc.status === "Approved" && !frm.is_new()) {
			// Check if training event already exists
			frappe.call({
				method: "frappe.client.get_list",
				args: {
					doctype: "Training Event",
					filters: {
						training_plan: frm.doc.name
					},
					fields: ["name"],
					limit: 1
				},
				callback: function(r) {
					const has_existing_event = r.message && r.message.length > 0;
					const button_label = has_existing_event ? 
						__("View Training Event") : 
						__("Create Training Events");
					
					frm.add_custom_button(button_label, function() {
						if (has_existing_event) {
							// Open existing event
							frappe.set_route("Form", "Training Event", r.message[0].name);
						} else {
							// Create new event
							frappe.call({
								method: "peoplenext.peoplenext.doctype.training_plan.training_plan.create_training_events_from_plan",
								args: {
									plan_name: frm.doc.name
								},
								callback: function(r2) {
									if (r2.message && r2.message.length > 0) {
										frappe.msgprint({
											message: __("Training event created successfully: {0}", [r2.message[0]]),
											indicator: 'green'
										});
										// Reload to show "View Training Event" button
										frm.reload_doc();
									}
								},
								error: function(r2) {
									frappe.msgprint({
										message: __("Error creating training event: {0}", [r2.message || "Unknown error"]),
										indicator: 'red'
									});
								}
							});
						}
					}, __("Actions"));
				}
			});
		}
		
		// Set color indicators
		frm.set_indicator_formatter('status', function(doc) {
			let indicator = 'orange';
			if (doc.status === 'Approved') {
				indicator = 'green';
			} else if (doc.status === 'Cancelled') {
				indicator = 'red';
			} else if (doc.status === 'Completed') {
				indicator = 'blue';
			} else if (doc.status === 'In Progress') {
				indicator = 'yellow';
			}
			return indicator;
		});
	},
	
	onload(frm) {
		if (frm.is_new()) {
			frm.set_value("prepared_by", frappe.session.user);
			frm.set_value("prepared_date", frappe.datetime.get_today());
			
			// Check if plan_month and plan_year are passed in URL
			const url_params = frappe.utils.get_query_params();
			if (url_params.plan_month) {
				frm.set_value("plan_month", url_params.plan_month);
			}
			if (url_params.plan_year) {
				frm.set_value("plan_year", parseInt(url_params.plan_year));
			}
			if (url_params.topic) {
				frm.set_value("training_topic", url_params.topic);
			}
			
			// If topic is passed, automatically load training needs
			if (url_params.topic && frm.doc.plan_month && frm.doc.plan_year) {
				setTimeout(function() {
					frm.trigger('load_topic_data');
				}, 500);
			}
		}
	},
	
	plan_month: function(frm) {
		// Month changed - no action needed
	},
	
	plan_year: function(frm) {
		// Year changed - no action needed
	},
	
	
	load_topic_data: function(frm) {
		const url_params = frappe.utils.get_query_params();
		if (url_params.topic && frm.doc.plan_month && frm.doc.plan_year) {
			// Get training needs for this topic and month/year
			frappe.call({
				method: "peoplenext.peoplenext.api.training_plan_calendar.get_training_needs_for_calendar",
				args: {
					month: frm.doc.plan_month,
					year: frm.doc.plan_year
				},
				callback: function(r2) {
					if (r2.message && r2.message.success) {
						const needs = r2.message.needs.filter(n => 
							n.training_topic === decodeURIComponent(url_params.topic) ||
							n.training_topic === url_params.topic
						);
						if (needs.length > 0) {
							// Show dialog to select employees and add to participants
							setTimeout(function() {
								show_participant_selection_dialog(frm, needs);
							}, 500);
						} else {
							frappe.msgprint({
								message: __("No training needs found for this topic"),
								indicator: "orange"
							});
						}
					}
				}
			});
		}
	}
});

frappe.ui.form.on("Training Plan Item", {
	calendar_topic: function(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (row.calendar_topic && frm.doc.training_plan_calendar) {
			// Get topic details from calendar
			frappe.call({
				method: "peoplenext.peoplenext.api.training_plan_calendar.get_calendar_topics",
				args: {
					calendar_name: frm.doc.training_plan_calendar
				},
				callback: function(r) {
					if (r.message && r.message.success) {
						let topic = r.message.topics.find(t => t.name === row.calendar_topic);
						if (topic) {
							frappe.model.set_value(cdt, cdn, "training_topic", topic.training_topic);
							frappe.model.set_value(cdt, cdn, "training_category", topic.training_category);
							frappe.model.set_value(cdt, cdn, "department", topic.department);
							if (topic.duration_days) {
								// Convert days to hours (assuming 8 hours per day)
								frappe.model.set_value(cdt, cdn, "duration_hours", topic.duration_days * 8);
							}
						}
					}
				}
			});
		}
	}
});

function show_participant_selection_dialog(frm, needs) {
	// Show dialog to select employees and add to participants
	let d = new frappe.ui.Dialog({
		title: __("Select Participants"),
		fields: [
			{
				fieldname: "info",
				fieldtype: "HTML",
				options: `<div class="alert alert-info">
					<strong>Total Employees:</strong> ${needs.length}<br>
					Select employees to add as participants.
				</div>`
			},
			{
				fieldname: "employee_selection",
				fieldtype: "HTML"
			}
		],
		primary_action_label: __("Add to Plan"),
		primary_action(values) {
			// Get selected employees
			let selected_needs = [];
			$('.employee-checkbox:checked').each(function() {
				selected_needs.push($(this).data('need-id'));
			});
			
			if (selected_needs.length === 0) {
				frappe.msgprint({
					message: __("Please select at least one employee"),
					indicator: "orange"
				});
				return;
			}
			
			// Add participants from selected training needs
			selected_needs.forEach(function(need_id) {
				const need = needs.find(n => n.name === need_id);
				if (need && need.employee) {
					// Check if participant already exists
					const existing = frm.doc.participants && frm.doc.participants.find(p => p.employee === need.employee);
					if (!existing) {
						frm.add_child("participants", {
							training_need: need_id,
							employee: need.employee,
							employee_name: need.employee_name,
							department: need.department
						});
					}
				}
			});
			
			frm.refresh_field("participants");
			d.hide();
			frappe.show_alert({
				message: __("Added {0} participant(s) to training plan", [selected_needs.length]),
				indicator: 'green'
			}, 3);
		}
	});
	
	// Build employee selection HTML
	let html = '<div class="employee-selection-container" style="max-height: 300px; overflow-y: auto; border: 1px solid #ddd; padding: 10px;">';
	html += '<div class="mb-2">';
	html += '<button type="button" class="btn btn-xs btn-primary" onclick="window.select_all_participants()">Select All</button> ';
	html += '<button type="button" class="btn btn-xs btn-secondary" onclick="window.deselect_all_participants()">Deselect All</button>';
	html += '</div>';
	html += '<div class="row">';
	
	needs.forEach(function(need) {
		html += '<div class="col-md-6 mb-2">';
		html += '<label class="checkbox-inline">';
		html += '<input type="checkbox" class="employee-checkbox" ';
		html += 'data-need-id="' + need.name + '" ';
		html += 'data-employee-id="' + (need.employee || '') + '" ';
		html += 'checked> ';
		html += (need.employee_name || need.employee || 'N/A') + ' (' + (need.department || 'N/A') + ')';
		html += '</label>';
		html += '</div>';
	});
	
	html += '</div></div>';
	
	d.fields_dict.employee_selection.$wrapper.html(html);
	
	// Add helper functions
	window.select_all_participants = function() {
		$('.employee-checkbox').prop('checked', true);
	};
	
	window.deselect_all_participants = function() {
		$('.employee-checkbox').prop('checked', false);
	};
	
	d.show();
}

function show_topic_planning_dialog(frm, topic, needs) {
	// Show dialog to select employees for this specific topic
	let d = new frappe.ui.Dialog({
		title: __("Plan Training: {0}", [topic.topic_name || topic.training_topic]),
		fields: [
			{
				fieldname: "info",
				fieldtype: "HTML",
				options: `<div class="alert alert-info">
					<strong>Topic:</strong> ${topic.topic_name || topic.training_topic}<br>
					<strong>Total Employees:</strong> ${needs.length}<br>
					<strong>Category:</strong> ${topic.training_category || 'N/A'}<br>
					Select employees for this training plan.
				</div>`
			},
			{
				fieldname: "employee_selection",
				fieldtype: "HTML"
			},
			{
				fieldname: "training_date",
				fieldtype: "Date",
				label: __("Training Date"),
				reqd: 1
			},
			{
				fieldname: "training_to_date",
				fieldtype: "Date",
				label: __("Training To Date")
			},
			{
				fieldname: "training_time_from",
				fieldtype: "Time",
				label: __("Time From")
			},
			{
				fieldname: "training_time_to",
				fieldtype: "Time",
				label: __("Time To")
			},
			{
				fieldname: "venue",
				fieldtype: "Data",
				label: __("Venue")
			},
			{
				fieldname: "trainer_name",
				fieldtype: "Data",
				label: __("Trainer Name")
			}
		],
		primary_action_label: __("Add to Plan"),
		primary_action(values) {
			// Get selected employees
			let selected_needs = [];
			let selected_employees = [];
			$('.employee-checkbox:checked').each(function() {
				selected_needs.push($(this).data('need-id'));
				selected_employees.push($(this).data('employee-id'));
			});
			
			if (selected_needs.length === 0) {
				frappe.msgprint({
					message: __("Please select at least one employee"),
					indicator: "orange"
				});
				return;
			}
			
			// Set training details
			frm.set_value("training_date", values.training_date);
			frm.set_value("training_to_date", values.training_to_date || values.training_date);
			frm.set_value("training_time_from", values.training_time_from);
			frm.set_value("training_time_to", values.training_time_to);
			frm.set_value("venue", values.venue);
			frm.set_value("trainer_name", values.trainer_name);
			
			// Add participants from selected training needs
			selected_needs.forEach(function(need_id) {
				const need = needs.find(n => n.name === need_id);
				if (need && need.employee) {
					// Check if participant already exists
					const existing = frm.doc.participants && frm.doc.participants.find(p => p.employee === need.employee);
					if (!existing) {
						frm.add_child("participants", {
							training_need: need_id,
							employee: need.employee,
							employee_name: need.employee_name,
							department: need.department
						});
					}
				}
			});
			
			frm.refresh_field("participants");
			d.hide();
			frappe.show_alert({
				message: __("Added {0} employee(s) to training plan", [selected_employees.length]),
				indicator: 'green'
			}, 3);
		}
	});
	
	// Build employee selection HTML
	let html = '<div class="employee-selection-container" style="max-height: 300px; overflow-y: auto; border: 1px solid #ddd; padding: 10px;">';
	html += '<div class="mb-2">';
	html += '<button type="button" class="btn btn-xs btn-primary" onclick="window.select_all_employees_topic()">Select All</button> ';
	html += '<button type="button" class="btn btn-xs btn-secondary" onclick="window.deselect_all_employees_topic()">Deselect All</button>';
	html += '</div>';
	html += '<div class="row">';
	
	needs.forEach(function(need) {
		html += '<div class="col-md-6 mb-2">';
		html += '<label class="checkbox-inline">';
		html += '<input type="checkbox" class="employee-checkbox" ';
		html += 'data-need-id="' + need.name + '" ';
		html += 'data-employee-id="' + (need.employee || '') + '" ';
		html += 'checked> ';
		html += (need.employee_name || need.employee || need.name);
		if (need.department) {
			html += ' <small class="text-muted">(' + need.department + ')</small>';
		}
		html += '</label>';
		html += '</div>';
	});
	
	html += '</div></div>';
	
	d.fields_dict.employee_selection.$wrapper.html(html);
	
	// Add helper functions
	window.select_all_employees_topic = function() {
		$('.employee-checkbox').prop('checked', true);
	};
	
	window.deselect_all_employees_topic = function() {
		$('.employee-checkbox').prop('checked', false);
	};
	
	d.show();
}

function show_topic_participant_selection(frm) {
	if (!frm.doc.training_plan_calendar) {
		frappe.msgprint({
			message: __("Please select a Training Plan Calendar first"),
			indicator: "orange"
		});
		return;
	}
	
	// Get calendar topics and training needs
	frappe.call({
		method: "peoplenext.peoplenext.api.training_plan_calendar.get_calendar_topics",
		args: {
			calendar_name: frm.doc.training_plan_calendar
		},
		callback: function(r1) {
			if (r1.message && r1.message.success) {
				frappe.call({
					method: "peoplenext.peoplenext.api.training_plan_calendar.get_training_needs_for_calendar",
					args: {
						calendar_name: frm.doc.training_plan_calendar
					},
					callback: function(r2) {
						if (r2.message && r2.message.success) {
							show_selection_dialog(frm, r1.message.topics, r2.message.needs);
						}
					}
				});
			}
		}
	});
}

function show_selection_dialog(frm, topics, needs) {
	let d = new frappe.ui.Dialog({
		title: __("Select Topics & Participants"),
		fields: [
			{
				fieldname: "selection",
				fieldtype: "HTML"
			}
		],
		primary_action_label: __("Add Selected to Schedule"),
		primary_action(values) {
			// Process selected items
			let selected_items = [];
			$('.topic-selection:checked').each(function() {
				let topic_name = $(this).data('topic-name');
				let topic_data = topics.find(t => t.name === topic_name);
				if (topic_data) {
					// Get selected training needs for this topic
					let selected_needs = [];
					$(`.need-checkbox[data-topic="${topic_name}"]:checked`).each(function() {
						selected_needs.push($(this).data('need-id'));
					});
					
					if (selected_needs.length > 0) {
						selected_items.push({
							topic: topic_data,
							needs: selected_needs
						});
					}
				}
			});
			
			if (selected_items.length === 0) {
				frappe.msgprint({
					message: __("Please select at least one topic with participants"),
					indicator: "orange"
				});
				return;
			}
			
			// Add items to schedule
			selected_items.forEach(function(item) {
				// Get employee IDs from selected needs
				let employee_ids = [];
				let need_docs = needs.filter(n => item.needs.includes(n.name));
				need_docs.forEach(function(need) {
					if (need.employee) {
						employee_ids.push(need.employee);
					}
				});
				
				frm.add_child("training_schedule", {
					calendar_topic: item.topic.name,
					training_topic: item.topic.training_topic,
					training_category: item.topic.training_category,
					department: item.topic.department,
					duration_hours: (item.topic.duration_days || 0) * 8,
					selected_training_needs: item.needs.join(","),
					selected_employees: JSON.stringify(employee_ids),
					expected_participants: employee_ids.length
				});
			});
			
			frm.refresh_field("training_schedule");
			d.hide();
			frappe.show_alert({
				message: __("Added {0} training(s) to schedule", [selected_items.length]),
				indicator: 'green'
			}, 3);
		}
	});
	
	// Build HTML for selection
	let html = '<div class="topic-selection-container">';
	
	topics.forEach(function(topic) {
		// Get needs for this topic
		let topic_needs = needs.filter(n => n.training_topic === topic.training_topic);
		
		html += `<div class="topic-section mb-4 p-3 border rounded">
			<div class="mb-2">
				<label class="checkbox-inline">
					<input type="checkbox" class="topic-selection" data-topic-name="${topic.name}">
					<strong>${topic.topic_name || topic.training_topic}</strong>
					${topic.training_category ? `<span class="badge badge-secondary ml-2">${topic.training_category}</span>` : ''}
				</label>
			</div>`;
		
		if (topic_needs.length > 0) {
			html += `<div class="ml-4">
				<small class="text-muted">Select participants:</small>
				<div class="row mt-2">`;
			
			topic_needs.forEach(function(need) {
				html += `<div class="col-md-4 mb-2">
					<label class="checkbox-inline">
						<input type="checkbox" class="need-checkbox" 
							data-topic="${topic.name}" 
							data-need-id="${need.name}">
						${need.employee_name || need.employee || need.name}
						${need.department ? ` (${need.department})` : ''}
					</label>
				</div>`;
			});
			
			html += `</div>
				<button type="button" class="btn btn-xs btn-primary mt-2" onclick="select_all_needs('${topic.name}')">Select All</button>
				<button type="button" class="btn btn-xs btn-secondary mt-2" onclick="deselect_all_needs('${topic.name}')">Deselect All</button>
			</div>`;
		} else {
			html += `<div class="ml-4 text-muted"><small>No matching training needs found</small></div>`;
		}
		
		html += '</div>';
	});
	
	html += '</div>';
	
	d.fields_dict.selection.$wrapper.html(html);
	
	// Add helper functions
	window.select_all_needs = function(topic_name) {
		$(`.need-checkbox[data-topic="${topic_name}"]`).prop('checked', true);
	};
	
	window.deselect_all_needs = function(topic_name) {
		$(`.need-checkbox[data-topic="${topic_name}"]`).prop('checked', false);
	};
	
	d.show();
}

function show_training_needs_dialog(frm, consolidate_by_topic) {
	frappe.call({
		method: "peoplenext.peoplenext.doctype.training_plan.training_plan.get_approved_training_needs",
		args: {
			consolidate_by_topic: consolidate_by_topic
		},
		callback: function(r) {
			if (r.message && r.message.length > 0) {
				let d = new frappe.ui.Dialog({
					title: consolidate_by_topic ? __("Select Consolidated Training Needs (Grouped by Topic)") : __("Select Training Needs"),
					fields: [
						{
							fieldname: "training_needs",
							fieldtype: "HTML"
						}
					],
					primary_action_label: __("Add Selected"),
					primary_action(values) {
						d.hide();
					}
				});
				
				let html = "<table class='table table-bordered'>";
				if (consolidate_by_topic) {
					// Store employees data in a global object for access
					window.training_needs_employees = {};
					
					html += "<thead><tr><th>Topic</th><th>Category</th><th>Department</th><th>Employees</th><th>Priority</th><th>Action</th></tr></thead><tbody>";
					r.message.forEach(function(need, index) {
						let employee_list = need.employees ? need.employees.map(e => e.employee_name || e.employee).join(", ") : "";
						let employee_count = need.employee_count || need.number_of_participants || 0;
						// Store employees data
						window.training_needs_employees[need.name] = need.employees || [];
						
						// Escape special characters for JavaScript
						let safe_topic = (need.training_topic || '').replace(/'/g, "\\'").replace(/"/g, '&quot;');
						let safe_category = (need.training_category || '').replace(/'/g, "\\'").replace(/"/g, '&quot;');
						let safe_consolidated = (need.consolidated_needs || '').replace(/'/g, "\\'").replace(/"/g, '&quot;');
						
						html += `<tr>
							<td><strong>${need.training_topic || ''}</strong></td>
							<td>${need.training_category || ''}</td>
							<td>${need.department || ''}</td>
							<td><span class="badge badge-info">${employee_count} employee(s)</span><br><small>${employee_list.substring(0, 100)}${employee_list.length > 100 ? '...' : ''}</small></td>
							<td>${need.priority || ''}</td>
							<td><button class="btn btn-xs btn-primary" onclick="add_consolidated_to_schedule('${need.name}', '${safe_topic}', '${safe_category}', '${safe_consolidated}', ${employee_count})">Add with Batch Selection</button></td>
						</tr>`;
					});
				} else {
					html += "<thead><tr><th>Training Need</th><th>Topic</th><th>Category</th><th>Department</th><th>Action</th></tr></thead><tbody>";
					r.message.forEach(function(need) {
						html += `<tr>
							<td>${need.name}</td>
							<td>${need.training_topic}</td>
							<td>${need.training_category || ''}</td>
							<td>${need.department || ''}</td>
							<td><button class="btn btn-xs btn-primary" onclick="add_to_schedule('${need.name}', '${need.training_topic}', '${need.training_category}')">Add</button></td>
						</tr>`;
					});
				}
				html += "</tbody></table>";
				
				d.fields_dict.training_needs.$wrapper.html(html);
				d.show();
			} else {
				frappe.msgprint(__("No approved training needs found for the selected date range"));
			}
		}
	});
}

window.add_to_schedule = function(need_id, topic, category) {
	// Add single training need to schedule
	cur_frm.add_child("training_schedule", {
		training_need: need_id,
		training_topic: topic,
		training_category: category
	});
	cur_frm.refresh_field("training_schedule");
};

window.add_consolidated_to_schedule = function(primary_need_id, topic, category, consolidated_needs, employee_count) {
	// Get employees data from stored object or fetch from server
	let employees = window.training_needs_employees && window.training_needs_employees[primary_need_id];
	
	if (!employees || employees.length === 0) {
		// Fetch employees from training needs
		let need_ids = consolidated_needs.split(",").map(n => n.trim());
		frappe.call({
			method: "frappe.client.get_list",
			args: {
				doctype: "Training Need",
				filters: { name: ["in", need_ids] },
				fields: ["employee", "employee_name", "department"],
				limit_page_length: 1000
			},
			callback: function(r) {
				if (r.message && r.message.length > 0) {
					employees = r.message.map(n => ({
						employee: n.employee,
						employee_name: n.employee_name,
						department: n.department
					}));
					show_batch_selection_dialog(primary_need_id, topic, category, consolidated_needs, employee_count, employees);
				} else {
					frappe.msgprint({
						message: __("No employees found for this training need"),
						indicator: "orange"
					});
				}
			}
		});
	} else {
		show_batch_selection_dialog(primary_need_id, topic, category, consolidated_needs, employee_count, employees);
	}
};

function show_batch_selection_dialog(primary_need_id, topic, category, consolidated_needs, total_employee_count, employees_data) {
	let employees = employees_data || [];
	
	if (!employees || employees.length === 0) {
		frappe.msgprint({
			message: __("No employees found for this training need"),
			indicator: "orange"
		});
		return;
	}
	
	// Create batch selection dialog
	let d = new frappe.ui.Dialog({
		title: __("Create Training Batches - {0}", [topic]),
		fields: [
			{
				fieldname: "batch_info",
				fieldtype: "HTML",
				options: `<div class="alert alert-info">
					<strong>Total Employees:</strong> ${total_employee_count}<br>
					<strong>Available Employees:</strong> ${employees.length}<br>
					<p>Select employees for each batch and specify training dates.</p>
				</div>`
			},
			{
				fieldname: "batches",
				fieldtype: "HTML"
			}
		],
		primary_action_label: __("Add Batches to Schedule"),
		primary_action(values) {
			// Get batch data from the form
			let batches = [];
			$('.batch-container').each(function() {
				let $batch = $(this);
				let batch_num = $batch.data('batch-number');
				let selected_employees = [];
				$batch.find('input[type="checkbox"]:checked').each(function() {
					selected_employees.push($(this).data('employee-id'));
				});
				
				if (selected_employees.length > 0) {
					batches.push({
						batch_number: batch_num,
						selected_employees: selected_employees,
						training_date: $batch.find('.batch-date').val(),
						training_to_date: $batch.find('.batch-to-date').val() || $batch.find('.batch-date').val(),
						training_time_from: $batch.find('.batch-time-from').val(),
						training_time_to: $batch.find('.batch-time-to').val(),
						venue: $batch.find('.batch-venue').val(),
						trainer_name: $batch.find('.batch-trainer').val()
					});
				}
			});
			
			if (batches.length === 0) {
				frappe.msgprint({
					message: __("Please select at least one batch with employees"),
					indicator: "orange"
				});
				return;
			}
			
			// Add batches to schedule
			batches.forEach(function(batch) {
				let selected_employees_data = employees.filter(e => batch.selected_employees.includes(e.employee));
				cur_frm.add_child("training_schedule", {
					training_need: primary_need_id,
					training_topic: topic,
					training_category: category,
					consolidated_training_needs: consolidated_needs,
					consolidated_employee_count: total_employee_count,
					expected_participants: batch.selected_employees.length,
					batch_number: batch.batch_number,
					selected_employees: JSON.stringify(batch.selected_employees),
					training_date: batch.training_date,
					training_to_date: batch.training_to_date,
					training_time_from: batch.training_time_from,
					training_time_to: batch.training_time_to,
					venue: batch.venue,
					trainer_name: batch.trainer_name
				});
			});
			
			cur_frm.refresh_field("training_schedule");
			d.hide();
			frappe.show_alert({
				message: __("Added {0} batch(es) for {1}", [batches.length, topic]),
				indicator: 'green'
			}, 3);
		}
	});
	
	// Build batch selection UI
	let batches_html = '<div id="batches-container"></div>';
	batches_html += '<button type="button" class="btn btn-sm btn-secondary mt-2" id="add-batch-btn">+ Add Batch</button>';
	
	d.fields_dict.batches.$wrapper.html(batches_html);
	
	// Add first batch by default
	let batch_count = 0;
	
	// Function to add new batch
	function add_new_batch() {
		batch_count++;
		let batch_html = create_batch_html(batch_count, employees);
		$('#batches-container').append(batch_html);
	}
	
	// Make function globally accessible for onclick
	window.add_new_batch = add_new_batch;
	
	// Add click handler for add batch button
	$('#add-batch-btn').on('click', function() {
		add_new_batch();
	});
	
	// Add first batch
	add_new_batch();
	
	d.show();
}

window.select_all_batch = function(batch_number) {
	$(`.batch-${batch_number}-employee`).prop('checked', true);
	update_batch_count(batch_number);
};

window.deselect_all_batch = function(batch_number) {
	$(`.batch-${batch_number}-employee`).prop('checked', false);
	update_batch_count(batch_number);
};

window.update_batch_count = function(batch_number) {
	let count = $(`.batch-${batch_number}-employee:checked`).length;
	$(`.selected-count-${batch_number}`).text(count);
};

window.remove_batch = function(btn) {
	$(btn).closest('.batch-container').remove();
};

// Helper function to create batch HTML
function create_batch_html(batch_number, employees) {
	let html = `<div class="batch-container mb-3 p-3 border rounded" data-batch-number="${batch_number}">
		<h5>Batch ${batch_number}</h5>
		<div class="row mb-2">
			<div class="col-md-3">
				<label>Training Date</label>
				<input type="date" class="form-control batch-date" required>
			</div>
			<div class="col-md-3">
				<label>Training To Date</label>
				<input type="date" class="form-control batch-to-date">
			</div>
			<div class="col-md-2">
				<label>Time From</label>
				<input type="time" class="form-control batch-time-from">
			</div>
			<div class="col-md-2">
				<label>Time To</label>
				<input type="time" class="form-control batch-time-to">
			</div>
			<div class="col-md-2">
				<button type="button" class="btn btn-sm btn-danger mt-4" onclick="window.remove_batch(this)">Remove</button>
			</div>
		</div>
		<div class="row mb-2">
			<div class="col-md-6">
				<label>Venue</label>
				<input type="text" class="form-control batch-venue" placeholder="Training venue">
			</div>
			<div class="col-md-6">
				<label>Trainer Name</label>
				<input type="text" class="form-control batch-trainer" placeholder="Trainer name">
			</div>
		</div>
		<div class="row">
			<div class="col-md-12">
				<label>Select Employees for Batch ${batch_number} (<span class="selected-count-${batch_number}">0</span> selected)</label>
				<div style="max-height: 200px; overflow-y: auto; border: 1px solid #ddd; padding: 10px;">
					<div class="mb-2">
						<button type="button" class="btn btn-xs btn-primary" onclick="window.select_all_batch(${batch_number})">Select All</button>
						<button type="button" class="btn btn-xs btn-secondary" onclick="window.deselect_all_batch(${batch_number})">Deselect All</button>
					</div>
					<div class="row">`;
	
	employees.forEach(function(emp, index) {
		let emp_name = (emp.employee_name || emp.employee || '').replace(/"/g, '&quot;').replace(/'/g, "&#39;");
		let emp_dept = (emp.department || '').replace(/"/g, '&quot;').replace(/'/g, "&#39;");
		html += `<div class="col-md-4 mb-2">
			<label class="checkbox-inline">
				<input type="checkbox" class="batch-${batch_number}-employee" 
					data-employee-id="${emp.employee}" 
					onchange="window.update_batch_count(${batch_number})">
				${emp_name} ${emp_dept ? '(' + emp_dept + ')' : ''}
			</label>
		</div>`;
	});
	
	html += `</div></div></div></div>`;
	return html;
}


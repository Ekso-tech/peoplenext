// Copyright (c) 2019, Frappe Technologies Pvt. Ltd. and Contributors
// MIT License. See license.txt

frappe.provide("frappe.dashboards");
frappe.provide("frappe.dashboards.chart_sources");

frappe.pages["dashboard-view"].on_page_load = function (wrapper) {
	frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Dashboard"),
		single_column: false,
	});

	frappe.dashboard = new Dashboard(wrapper);
	$(wrapper).bind("show", function () {
		// window.dashboard_grid_parts = 24;
		frappe.dashboard.container.empty();
		frappe.dashboard.show();
		let wrapper = this; frappe.db.get_doc("Dashboard", frappe.dashboard.dashboard_name).then(async function(dashboard) {
			if(dashboard) {
				if (dashboard.custom_has_navbar) {
					render_navbar(wrapper, dashboard);
				}
				else {
					wrapper.page.sidebar.remove();
				}

				const role_profile = get_user_role_profile();
				if (dashboard.hide_topbar && dashboard.hide_topbar_for_role_profile === role_profile) {
					hide_topbar(wrapper, dashboard);
					hide_user_options(wrapper, dashboard);
				}
			}
		})
		$('#page-dashboard-view .sidebar-toggle-btn').off('click.dashboardNavbarClick').on('click.dashboardNavbarClick', function() {
			const sidebar_display = $(wrapper.page.sidebar).css("display");
			if (sidebar_display === "none") {
				$('.dashboard').removeClass('col-lg-10');
				$('.dashboard').addClass('col-lg-12');
				frappe.dashboard.container.empty();
				frappe.dashboard.refresh();
			} else {
				$('.dashboard').removeClass('col-lg-12');
				$('.dashboard').addClass('col-lg-10');
				frappe.dashboard.container.empty();
				frappe.dashboard.refresh();
			}
		});

	});
};

function get_user_role_profile() {
	const user_info = frappe.boot.user_info[frappe.session.user];
	if (!user_info) return;

	const role_profile_name = user_info.role_profile_name;
	return role_profile_name;
}

function hide_user_options(wrapper, dashboard) {
	const to_remove_options = ['View Website', 'Toggle Full Width', 'Toggle Theme'];
	to_remove_options.forEach((item) => {
		const element = $(`.navbar-nav #toolbar-user .dropdown-item:contains(${item})`)
		element.hide();
	})
}

function hide_topbar(wrapper, dashboard) {
	$('.search-bar').hide();

	const dropdown_notifications = $('.navbar-nav .dropdown-notifications')
	const vertical_bar = $('.navbar-nav .vertical-bar')
	const dropdown_help = $('.navbar-nav .dropdown-help')

	dropdown_notifications.hide();
	vertical_bar.hide();
	vertical_bar.css('border-right', 'none');
	dropdown_help.hide();
	dropdown_help.find('.nav-link').hide();

}

async function render_navbar(wrapper, dashboard) {
	await $('head').append( $('<link rel="stylesheet" type="text/css" />').attr('href', '/assets/fpatch/js/frappe/widgets/dashboard_styles.css') );
	$('.page-content').css({
		'display': 'flex',
		'align-content' : 'flex-start',
	});
	let page_content_div = $('#page-dashboard-view .page-content');
	wrapper.page.sidebar.html(`<ul></ul>`).appendTo(page_content_div);
	$('.dashboard').addClass('col-lg-10');
	wrapper.page.sidebar.css('order', '-1');
	wrapper.page.sidebar.css('padding-left', '0');
	wrapper.page.sidebar.css('z-index', '1000');
	dashboard.custom_navbar_fields.forEach((record) => {
		let fontWeight = 'none';
		let labelDiv;
		// const dashboardName = window.current_dashboard.dashboard_name;
		const currentURL = window.location.href;

		if (!record.link) {
			frappe.throw(`No link configured for <strong>${record.label}</strong>`)
		}

		if (currentURL === record.link) {
			fontWeight = 'bold';
		}

		if (record.link) {
			record.link = record.link.replace('%20', ' ');
		}

		if (record.show_svg_image && record.label_svg_code) {
			let image = record.label_svg_code;
			labelDiv = $(`
				<div class="dashboard-navbar-items">
					${image} <a style="text-decoration: none; font-weight: ${fontWeight};" href=${encodeURI(record.link)}>${record.label}</a>
				</div>
			`)
		} else {
			labelDiv = $(`
				<div class="dashboard-navbar-items">
					<a style="text-decoration: none; font-weight: ${fontWeight};" href=${encodeURI(record.link)}>${record.label}</a>
				</div>
			`)
		}
		labelDiv.appendTo(wrapper.page.sidebar);
	})
}

class Dashboard {
	constructor(wrapper) {
		this.wrapper = $(wrapper);
		$(`<div class="dashboard" style="overflow: visible">
			<div class="dashboard-graph"></div>
		</div>`).appendTo(this.wrapper.find(".page-content").empty());
		this.container = this.wrapper.find(".dashboard-graph");
		this.page = wrapper.page;
		this.set_filters_from_query_params()
	}

	set_filters_from_query_params() {
		const filters = Object.fromEntries(this.get_filters_from_query_params());
		if (!$.isEmptyObject(filters)) {
			this.filters = filters;
			let dashboard_filters = localStorage.getItem("dashboard_filters");
			let global_filters = localStorage.getItem(`global_dashboard_user_filters_${frappe.session.user}`);
			if($.isEmptyObject(dashboard_filters)) {
				dashboard_filters = new Map();
			}
			else {
				dashboard_filters = JSON.parse(dashboard_filters);
			}
			dashboard_filters[this.dashboard_name] = filters;
			global_filters = filters;
			localStorage.setItem("dashboard_filters", JSON.stringify(dashboard_filters));
			localStorage.setItem(`global_dashboard_user_filters_${frappe.session.user}`,JSON.stringify(global_filters));
		}
		return;
	}

	get_filters_from_query_params() {
		// const searchParams = new URLSearchParams(window.location.search);
		const hash = window.location.hash;
		const query_string = hash.includes('?') ? hash.split('?')[1] : '';
		const searchParams = new URLSearchParams(query_string);

		if (searchParams) {
			let filters = new Map();
			for (let [key, value] of searchParams.entries()) {
				filters.set(key, value);
			}
			return filters;
		}
	}

	show() {
		this.route = frappe.get_route();
		this.set_breadcrumbs();
		if (this.route.length > 1) {
			// from route
			this.show_dashboard(this.route.slice(-1)[0]);
		} else {
			// last opened
			if (frappe.last_dashboard) {
				frappe.set_re_route("dashboard-view", frappe.last_dashboard);
			} else {
				// default dashboard
				frappe.db.get_list("Dashboard", { filters: { is_default: 1 } }).then((data) => {
					if (data && data.length) {
						frappe.set_re_route("dashboard-view", data[0].name);
					} else {
						// no default, get the latest one
						frappe.db.get_list("Dashboard", { limit: 1 }).then((data) => {
							if (data && data.length) {
								frappe.set_re_route("dashboard-view", data[0].name);
							} else {
								// create a new dashboard!
								frappe.new_doc("Dashboard");
							}
						});
					}
				});
			}
		}
	}

	show_dashboard(current_dashboard_name) {
		// if (this.dashboard_name !== current_dashboard_name) {
			this.dashboard_name = current_dashboard_name;
			let title = this.dashboard_name;
			if (!this.dashboard_name.toLowerCase().includes(__("dashboard"))) {
				// ensure dashboard title has "dashboard"
				title = __("{0} Dashboard", [__(title)]);
			}
			let dashboardNameMap = frappe.boot.dashboardNameMap;
			if (!dashboardNameMap) {
				dashboardNameMap = frappe.boot.dashboardNameMap = {};
				for (let row of frappe.boot.dashboards) {
					dashboardNameMap[row.name] = row
				}
			}

			const customLabel = dashboardNameMap[this.dashboard_name]?.custom_label?.trim() || "";
			if(customLabel !== "") {
				title = __(customLabel);
			}

			this.page.set_title(__(title));
			this.set_dropdown();
			this.setup_filter_button();
			this.container.empty();
			this.refresh();

		// }
		this.charts = {};
		frappe.last_dashboard = current_dashboard_name;
		window.current_dashboard = this;
	}

	set_breadcrumbs() {
		frappe.breadcrumbs.add("Desk", "Dashboard");
	}

	async refresh() {
		this.filters = {};
		let default_filters = await this.get_previous_filters();
		frappe.run_serially([() => this.render_cards(default_filters), () => this.render_charts(default_filters)]);
	}

	async get_previous_filters() {
		let previous_filters = localStorage.getItem("dashboard_filters");
		let global_filters = localStorage.getItem(`global_dashboard_user_filters_${frappe.session.user}`);

		if (global_filters){
			global_filters = JSON.parse(global_filters);
			this.set_filter_values(global_filters);
			return global_filters;
		}

		if (!$.isEmptyObject(previous_filters)) {
			previous_filters = JSON.parse(previous_filters);
			this.set_filter_values(previous_filters[this.dashboard_name]);
			return previous_filters[this.dashboard_name];
		}
		else {
			let dashboard_filters = new Map();
			let filters = await this.get_value_for_filters();
			if ($.isEmptyObject(filters)) {
				filters = {};
			}
			this.set_filter_values(filters);
			return filters;
		}
	}

	async get_value_for_filters() {
		let default_filters;
		if (!this.filters) {
			let res = await frappe.call('frappe.desk.doctype.dashboard.dashboard.get_default_value_for_filters', {
				dashboard_name : this.dashboard_name,
				user : frappe.user.name
			})

			if (res.exc && res.message.error) {
				frappe.throw('Not able to fetch default value for filters in dashboard');
			}
			default_filters = res.message;
		}
		return default_filters;
	}

	async render_charts(default_filters) {
		return this.get_permitted_items(
			"frappe.desk.doctype.dashboard.dashboard.get_permitted_charts"
		).then((charts) => {
			debugger
			if (!charts.length) {
				frappe.msgprint(
					__("No Permitted Charts on this Dashboard"),
					__("No Permitted Charts")
				);
			}

			frappe.dashboard_utils.get_dashboard_settings().then((settings) => {
				let chart_config = settings.chart_config ? JSON.parse(settings.chart_config) : {};
				this.charts = charts.map((chart) => {
					let chart_label = chart?.label ? chart.label : chart.chart;
					return {
						chart_name: chart.chart,
						label: chart_label,
						chart_settings: chart_config[chart.chart] || {},
						...chart,
					};
				});

				if ($.isEmptyObject(this.filters) && !$.isEmptyObject(default_filters)) {
					this.filters = default_filters;
				}
				else if(!$.isEmptyObject(default_filters)){
					this.filters = Object.assign({}, this.filters, default_filters);
				}

				this.chart_group = new frappe.widget.WidgetGroup({
					title: null,
					container: this.container,
					type: "chart",
					columns: 2,
					dashboard_name: this.dashboard_name,
					options: {
						allow_sorting: false,
						allow_create: false,
						allow_delete: false,
						allow_hiding: false,
						allow_edit: false,
					},
					widgets: this.charts,
					dashboard_filters : this.filters,
				});
			});
		});
	}

	render_cards(default_filters) {
		return this.get_permitted_items(
			"frappe.desk.doctype.dashboard.dashboard.get_permitted_cards"
		).then((cards) => {
			if (!cards.length) {
				return;
			}

			this.number_cards = cards.map((card) => {
				return {
					name: card.card,
				};
			});

			if ($.isEmptyObject(this.filters) && !$.isEmptyObject(default_filters)) {
				this.filters = default_filters;
			}
			else if(!$.isEmptyObject(default_filters)){
				this.filters = Object.assign({}, this.filters, default_filters);
			}

			this.number_card_group = new frappe.widget.WidgetGroup({
				container: this.container,
				type: "number_card",
				columns: 3,
				options: {
					allow_sorting: false,
					allow_create: false,
					allow_delete: false,
					allow_hiding: false,
					allow_edit: false,
				},
				widgets: this.number_cards,
				dashboard_filters: this.filters
			});
		});
	}

	get_permitted_items(method) {
		return frappe
			.xcall(method, {
				dashboard_name: this.dashboard_name,
				dashboard_filters: this.filters
			})
			.then((items) => {
				return items;
			});
	}

	set_dropdown() {
		this.page.clear_menu();

		this.page.add_menu_item(__("Edit"), () => {
			frappe.set_route("Form", "Dashboard", frappe.dashboard.dashboard_name);
		});

		this.page.add_menu_item(__("New"), () => {
			frappe.new_doc("Dashboard");
		});

		// this.page.add_menu_item(__("Drag Mode"), () => {
		// 	window.dashboard_chart_group_widgets = this.chart_group.widgets_list;
		//
		// 	this.wrapper.find('.page-actions').prepend('<div id="drag-mode-save"></div>');
		// 	this.wrapper.find('#drag-mode-save').html(
		// 		`<button class="btn btn-primary" style="margin: 2px" id="exit-drag-mode">Exit Drag Mode</button><button class="btn btn-primary" style="margin: 2px" id="save-drag-configs">Save Configs</button>`
		// 	)
		//
		// 	this.chart_group.widgets_list.forEach((widget) => {
		// 		widget.enable_dragging_resizing();
		// 	})
		//
		// 	$('#exit-drag-mode').on("click", function() {
		// 		window.dashboard_chart_group_widgets.forEach((widget) => {
		// 			widget.disable_dragging_resizing();
		// 		})
		// 	})
		//
		// 	$('#save-drag-configs').on("click", async function() {
		// 		let configs = {
		// 			"charts": {}
		// 		};
		// 		const total_width = $('.widget-group').outerWidth(true);
		// 		window.dashboard_chart_group_widgets.forEach((widget) => {
		// 			let number_of_grids = window.dashboard_grid_parts;
		// 			let chart = widget.chart;
		// 			let jquery_obj = widget.body.prevObject;
		// 			let rect = jquery_obj[0].getBoundingClientRect();
		// 			let x = Number(rect.x - widget.chart_group_dimensions.left) * number_of_grids / Number(total_width);
		// 			let y = Number(rect.y - widget.chart_group_dimensions.top) * number_of_grids / Number(total_width);
		// 			let height = Number(rect.height) * number_of_grids / Number(total_width);
		// 			let width = Number(rect.width) * number_of_grids /  Number(total_width);
		// 			configs["charts"][chart] = {
		// 				x: x,
		// 				y: y,
		// 				height: height,
		// 				width: width
		// 			}
		// 			widget.disable_dragging_resizing();
		// 		})
		// 		configs = JSON.stringify(configs, null, 2);
		// 		frappe.db.set_value("Dashboard", frappe.dashboard.dashboard_name, "custom_formatting", configs);
		// 		// frappe.db.set_value("Dashboard", frappe.dashboard.dashboard_name, "has_custom_formatting", 1);
		// 		frappe.msgprint("Configurations saved successfully!");
		// 		window.current_dashboard.container.empty();
		// 		await window.current_dashboard.refresh();
		// 	})
		// })

		this.page.add_menu_item(__("Refresh All"), () => {
			this.chart_group && this.chart_group.widgets_list.forEach((chart) => chart.refresh());
			this.number_card_group &&
				this.number_card_group.widgets_list.forEach((card) => card.render_card());
		});

		frappe.db.get_list("Dashboard").then((dashboards) => {
			dashboards.map((dashboard) => {
				let name = dashboard.name;
				if (name != this.dashboard_name) {
					this.page.add_menu_item(
						name,
						() => frappe.set_route("dashboard-view", name),
						1
					);
				}
			});
		});
	}

	setup_filter_button() {
		if (this.in_customize_mode) return;

		this.is_document_type = false;

		if (this.filter_button) return;
		//find if previous filter buttons are present and remove them
		let prev_filter_buttons = $('.filter-chart.btn.btn-xs.pull-right')
		if (prev_filter_buttons.length > 0) {
			prev_filter_buttons.remove();
		}

		this.filter_button = $(
			`<div class="filter-chart btn btn-xs pull-right">
				${frappe.utils.icon("filter", "sm")}
			</div>`
		);
		this.filter_button.appendTo(this.wrapper.find(".page-actions"));
		this.filter_button.on("click", () => {
			let fields;
			this.get_filters_for_dashboard(this.dashboard_name)
				.then((filters) => {
					if (!this.is_document_type) {
						if (!filters) {
							fields = [
								{
									fieldtype: "HTML",
									options: __("No Filters Set"),
								},
							];
						} else {
							fields = filters
								.filter((df) => df.fieldname)
								.map((df) => {
									Object.assign(df, df.dashboard_config || {});
									return df;
								});
						}
					} else {
						fields = [
							{
								fieldtype: "HTML",
								fieldname: "filter_area",
							},
						];
					}
					this.setup_filter_dialog(fields);
				});
		});
	}
	setup_filter_dialog(fields) {
		this.setup_get_query_for_fields(fields);
		let me = this;
		let dialog = new frappe.ui.Dialog({
			title: __("Set Filters for {0}", [this.dashboard_name]),
			fields: fields,
			primary_action: function () {
				let values = this.get_values();
				if (values) {
					this.hide();
					me.filters = values;
					// me.save_dashboard_config_for_user({ filters: me.filters });
					// me.save_card_config_for_user({ filters: me.filters })
					me.set_filter_values(values);
					me.fetch_and_update_card();
				}
			},
			primary_action_label: "Set",
		});

		dialog.show();
		dialog.set_values(this.filters);
	}

	setup_get_query_for_fields(fields) {
		fields.forEach(function(field) {
			if ('filters' in field) {
				field['get_query'] = function() {
					filters : field['filters']
				}
			}
		})
	}

	// set_filter_values(filters) {
	// 	let dashboard_filters = localStorage.getItem("dashboard_filters");
	// 	if($.isEmptyObject(dashboard_filters)) {
	// 		dashboard_filters = new Map();
	// 	}
	// 	else {
	// 		dashboard_filters = JSON.parse(dashboard_filters);
	// 	}
	// 	dashboard_filters[this.dashboard_name] = filters;
	// 	localStorage.setItem("dashboard_filters", JSON.stringify(dashboard_filters));
	// }

	set_filter_values(filters) {
		let dashboard_filters = localStorage.getItem("dashboard_filters");
		let global_filters = localStorage.getItem(`global_dashboard_user_filters_${frappe.session.user}`);
		if (global_filters){
			global_filters = JSON.parse(global_filters);
		}
		if($.isEmptyObject(dashboard_filters)) {
			dashboard_filters = new Map();
		}
		else {
			dashboard_filters = JSON.parse(dashboard_filters);
		}
		// console.log(filters);
		const colors = [
			'green',
			'cyan',
			'blue',
			'orange',
			'yellow',
			'grey',
			'red',
			'pink',
			'purple',
			'light-blue',
		]
		let filtersHTML = '';
		if($.isEmptyObject(filters)) {
			filters = {};
		}
		for (let key of Object.keys(filters)) {
            let keyLength = key.toString().length;
            let index = keyLength % colors.length;
			filtersHTML += `
				<div
					class="
					flex indicator-pill no-indicator-dot ellipsis filterbox-content
					${colors[index]}
					"
					style="border: 1px solid #ccc; padding: 10px; border-radius: 18px; min-height: 40px; display: inline-flex; align-items: center;">
					${frappe.unscrub(key)}:&nbsp;<strong>${filters[key]}</strong>
					<span class="close filterbox-close" filter-key="${key}" style="margin-left: 10px; line-height: 2; vertical-align: middle;">
						×
					</span>
				</div>

			`
		}
		// console.log(this.wrapper.find('.page-actions'));
		if(this.wrapper.find('.filterbox').length === 0) {
			this.wrapper.find('.page-actions').prepend('<div class="filterbox"></div>');
		}
		this.wrapper.find('.filterbox').html(filtersHTML);

		this.wrapper.find('.filterbox-content').click((e) => {
			this.filter_button.click();
		})


		this.wrapper.find('.filterbox-close').click(e => {
			const keyToDrop = e.currentTarget.attributes['filter-key']?.value;
			if (keyToDrop) {
				delete this.filters[keyToDrop];
				this.set_filter_values(this.filters);
				this.container.empty();
				this.refresh();
				this.chart_group?.widgets_list.forEach((chart) => chart.refresh());
				this.number_card_group?.widgets_list.forEach((card) => card.render_card());
				e.stopPropagation();
			}
		})
		this.wrapper.find('.filterbox-content').on('mouseover', (event) => {
			$(event.currentTarget).css('cursor', 'pointer');
			$(event.currentTarget).css('border', 'none');
		})

		this.wrapper.find('.filterbox-content').on('mouseout', () => {
			$(event.currentTarget).css('cursor', 'default');
			$(event.currentTarget).css('border', '1px solid #ccc');
		})

		dashboard_filters[this.dashboard_name] = filters;
		global_filters = filters
		localStorage.setItem("dashboard_filters", JSON.stringify(dashboard_filters));
		localStorage.setItem(`global_dashboard_user_filters_${frappe.session.user}`,JSON.stringify(global_filters));
	}

	save_dashboard_config_for_user(config, reset = 0) {
		let dashboard_settings = {}
		Object.assign(dashboard_settings, config);
		frappe.xcall(
			"frappe.desk.doctype.dashboard_settings.dashboard_settings.save_dashboard_config",
			{
				reset: reset,
				config: dashboard_settings,
				dashboard_name: this.dashboard_name,
			}
		);
	}

	async save_card_config_for_user(config, reset = 0) {
		let card_settings = {}
		Object.assign(card_settings, config);
		frappe.xcall(
			"frappe.desk.doctype.dashboard_settings.dashboard_settings.save_card_config",
			{
				reset: reset,
				config: card_settings,
				cardnames: this.number_cards.map(card => card.name)
			}
		);
	}

	async has_dashboard_permission() {
		return frappe.boot.dashboards.map(item => item.name).includes(this.dashboard_name);
	}

	async fetch_and_update_card() {
		await this.container.html('');
		let default_filters = await this.get_previous_filters();
		frappe.run_serially([() => this.render_cards(default_filters), () => this.render_charts(default_filters)]);
	}
	update_card_filters(cardname) {
		let method = 'frappe.desk.doctype.number_card.number_card.update_card_filters'
		frappe.xcall(method, { cardname: cardname, dashboard_filters: this.filters })

	}
	get_filters_for_dashboard(dashboard) {
		return this.get_permitted_items(
			"frappe.desk.doctype.dashboard.dashboard.get_dashboard_filters"
		)

	}
}

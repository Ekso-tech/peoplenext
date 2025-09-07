frappe.widget.widget_factory.number_card.prototype.render_card = async function render_card() {
	this.prepare_actions();
	this.title = this.card_doc && this.card_doc.label;
	this.set_title();
	this.set_loading_state();

	if (!this.card_doc.type) {
		this.card_doc.type = "Document Type";
	}

	this.settings = this.get_settings(this.card_doc.type);
	await this.get_data();

	this.render_number();
	this.render_stats();
	this.apply_card_styles();
}

frappe.widget.widget_factory.number_card.prototype.get_settings = function get_settings(type) {

	// this.filters = this.dashboard_filters ? this.dashboard_filters : this.get_filters();

	this.filters = this.get_filters();
	if (!$.isEmptyObject(this.dashboard_filters)) {
		for (const [key, value] of Object.entries(this.dashboard_filters)) {
			this.filters[key] = value;
			// this.filters.key = value;
		}
	}

	const settings_map = {
		Custom: {
			method: this.card_doc.method,
			args: {
				filters: this.filters,
			},
			get_number: (res) => this.get_number_for_custom_card(res),
		},
		Report: {
			method: "frappe.desk.query_report.run",
			args: {
				report_name: this.card_doc.report_name,
				filters: this.filters,
				ignore_prepared_report: 1,
			},
			get_number: (res) => this.get_number_for_report_card(res),
		},
		"Document Type": {
			method: "frappe.desk.doctype.number_card.number_card.get_result",
			args: {
				doc: this.card_doc,
				filters: this.filters,
			},
			get_number: (res) => this.get_number_for_doctype_card(res),
		},
	};
	return settings_map[type];

}

frappe.widget.widget_factory.number_card.prototype.apply_card_styles = function apply_card_styles() {
	const card_color = this.card_doc.color;
	const card_background_color = this.card_doc.custom_background_color;
	const card_title = this.card_doc.name;
	if (card_background_color) {
		this.widget.attr('style', `background-color : ${card_background_color}`);
	}
	if (card_color) {
		this.head.attr('style', `color : ${card_color}`);
		$(`span[title='${card_title}']`).attr('style', `color : ${card_color}`);
	}
}

frappe.widget.widget_factory.number_card.prototype.make_card = function make_card() {
	const cardName = this.number_card_name || this.name;
	const card = frappe.boot.number_card_map[cardName];
	if (!card) {
		if (this.document_type) {
			frappe.run_serially([
				() => this.create_number_card(),
				() => this.render_card(),
			]);
		} else {
			// widget doesn't exist so delete
			this.delete(false);
			return;
		}
	} else {
		this.card_doc = card;
		this.render_card();
	}

	this.set_events();
}

frappe.widget.widget_factory.number_card.prototype.render_number = function render_number() {
	const style_attr = this.card_doc.color ? `style="color: ${this.card_doc.color};"` : "";
	let numberDiv;

	let image = this.get_label_image();

	if (image) {
		numberDiv = `<div class="number" ${style_attr}>${image} ${this.formatted_number}</div>`;
	} else {
		numberDiv = `<div class="number" ${style_attr}>${this.formatted_number}</div>`;
	}

	$(this.body).html(`<div class="widget-content">
			${numberDiv}
		</div>`);
}

frappe.widget.widget_factory.number_card.prototype.get_label_image = function get_label_image() {
	if (!this.card_doc.show_svg_image) return null;

	const svgImage = `${this.card_doc.label_svg_code}`;
	return svgImage;
}
frappe.widget.widget_factory.number_card.prototype.get_percentage_stats = async function get_percentage_stats() {
	if (this.card_doc.type === "Report" && this.card_doc.percentage_stat_field) {
		const result = await this.get_percentage_stats_for_type_report();
		this.percentage_stat = frappe.utils.shorten_number(result);
		return;
	}

	return frappe
		.xcall("frappe.desk.doctype.number_card.number_card.get_percentage_difference", {
			doc: this.card_doc,
			filters: this.filters,
			result: this.number,
		})
		.then((res) => {
			if (res !== undefined) {
				this.percentage_stat = frappe.utils.shorten_number(res);
			}
		});
}


frappe.widget.widget_factory.number_card.prototype.get_percentage_stats_for_type_report = function get_percentage_stats_for_type_report() {
	if(this.card_doc.type !== "Report") return;

	const percentage_stat_field = this.card_doc.percentage_stat_field;
	const percentage_stats = this.data.result[0][percentage_stat_field];
	if (percentage_stats === undefined) {
		frappe.throw('No valid <strong>percentage_stat_field</strong> found!');
	}

	return percentage_stats;
}


frappe.widget.widget_factory.number_card.prototype.render_stats = function render_stats() {

	if (["Document Type", "Report"].includes(this.card_doc.type)) {

		res = (Boolean(this.card_doc.percentage_stat_field) && Boolean(this.card_doc.percentage_stat_text))
		if (this.card_doc.show_percentage_stats || res) {
			let caret_html = "";
			let color_class = "";

			return this.get_percentage_stats().then(() => {
				if (this.percentage_stat == 0 || this.percentage_stat == undefined) {
					color_class = "grey-stat";
				} else if (this.percentage_stat > 0) {
					caret_html = `<span class="indicator-pill-round green">
							${frappe.utils.icon("es-line-arrow-up-right", "xs")}
						</span>`;
					color_class = "green-stat";
				} else {
					caret_html = `<span class="indicator-pill-round red">
							${frappe.utils.icon("arrow-down-right", "xs")}
						</span>`;
					color_class = "red-stat";
				}

				const stats_qualifier_map = {
					Daily: __("since yesterday"),
					Weekly: __("since last week"),
					Monthly: __("since last month"),
					Yearly: __("since last year"),
				};

				let stats_qualifier;

				if (this.card_doc.type === "Report" && !$.isEmptyObject(this.card_doc.percentage_stat_text)) {
					stats_qualifier = this.card_doc.percentage_stat_text;
				}
				else {
					stats_qualifier = stats_qualifier_map[this.card_doc.stats_time_interval];
				}

				let stat = (() => {
					if (this.percentage_stat == undefined) return NaN;
					const parts = this.percentage_stat.split(" ");
					const symbol = parts[1] || "";
					return Math.abs(parts[0]) + " " + symbol;
				})();

				// don't show stats if not valid number - skip showing `NaN %` in card
				if (isNaN(stat)) return;

				$(this.body).find(".widget-content").append(`<div class="card-stats ${color_class}">
					<span class="percentage-stat-area">
						${caret_html} ${stat} % ${stats_qualifier}
					</span>
				</div>`);
			});
		}
	}
}

frappe.widget.widget_factory.number_card.prototype.set_formatted_number = function set_formatted_number(df) {
	const default_country = frappe.sys_defaults.country;
	const shortened_number = frappe.utils.shorten_number(this.number, default_country, 5);
	let number_parts = shortened_number.split(" ");

	const symbol = number_parts[1] || "";
	const original_number_part = number_parts[0];
	console.log("number_parts", number_parts);

	try {
		number_parts[0] = window.convert_old_to_new_number_format(number_parts[0]);
		const formatted_number = $(frappe.format(number_parts[0], df)).text();
		this.formatted_number = formatted_number + " " + __(symbol);
	} catch (error) {
		console.error("Error in number formatting:", error);
		console.log("Falling back to original number format");
		this.formatted_number = original_number_part + " " + __(symbol);
	}
}

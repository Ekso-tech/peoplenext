from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.custom.doctype.property_setter.property_setter import make_property_setter

CUSTOM_FIELDS = {
	"Report": [
		{
			"fieldname": "formatting_json",
			"fieldtype": "JSON",
			"insert_after": "report_script",
			"label": "Formatting JSON",
			"default": "[]"
		}
	],
	"Dashboard": [
		{
			"fieldname": "hide_topbar",
			"fieldtype": "Check",
			"label": "Hide TopBar",
			"insert_after": "has_custom_formatting",
		},
		{
			"fieldname": "hide_topbar_for_role_profile",
			"fieldtype": "Link",
			"label": "Hide TopBar For Role Profile",
			"options": "Role Profile",
			"insert_after": "hide_topbar",
			"depends_on": "eval:doc.hide_topbar===1",
			"mandatory_depends_on": "eval:doc.hide_topbar===1"
		}

	],
	# "Dashboard Chart": [
	# 	{
	# 		"fieldname": "show_filters_on_chart",
	# 		"fieldtype": "Check",
	# 		"insert_after": "type",
	# 		"label": "Show Filters on Chart"
	# 	},
	# 	{
	# 		"fieldname": "table_formatter_section",
	# 		"fieldtype": "Section Break",
	# 		"insert_after": "show_filters_on_chart",
	# 		"label": "Formatters",
	# 		"depends_on": 'eval:doc.type==="Table"',
	# 	},
	# 	{
	# 		"fieldname": "table_formatter",
	# 		"fieldtype": "Table",
	# 		"insert_after": "table_formatter_section",
	# 		"label": "Formatters",
	# 		"options": "Dashboard Chart Table Formatter",
	# 		"depends_on": 'eval:doc.type==="Table"',
	# 	},
	# 	{
	# 		"fieldname": "after_render_script",
	# 		"fieldtype": "Code",
	# 		"insert_after": "table_formatter",
	# 		"label": "After Render Script",
	# 		"depends_on": 'eval:doc.type==="Table"',
	# 		"description": """
	# 				This script will be called after the table is rendered,
	# 				this is useful for adding custom actions to the table<br>
	# 				will be called with the following arguments:<br>
	# 				(me) => {
	# 					me.chart_doc.after_render_script
	# 				}
	# 		""",
	# 	},
	# ],
	"Number Card": [
		{
			"fieldname": "show_svg_image",
			"fieldtype": "Check",
			"insert_after": "label",
			"label": "Show SVG Image In Label",
			"default": 0
		},
		{
			"fieldname": "label_svg_code",
			"fieldtype": "Code",
			"insert_after": "show_svg_image",
			"label": "Label SVG",
			"depends_on": "eval:doc.show_svg_image===1"
		},
		{
			"fieldname": "percentage_stat_field",
			"fieldtype": "Data",
			"insert_after": "report_function",
			"label": "Percentage Stat Field",
			"depends_on": "eval:doc.type==='Report'",
			"default": ""
		},
		{
			"fieldname": "percentage_stat_text",
			"fieldtype": "Data",
			"insert_after": "percentage_stat_field",
			"label": "Percentage Stat Text",
			"depends_on": "eval:doc.type==='Report'",
			"default": ""
		}
	]
}

def setup_custom_field():
	"""
	Purpose:
	"""
	create_custom_fields(CUSTOM_FIELDS)


def create_property_setter():
	type_options = [
		"Line",
		"Bar",
		"Horizontal Bar",
		"Progress Bar",
		"Percentage",
		"Pie",
		"Donut",
		"Heatmap",
		"Table",
		"Map",
		"HTML",
	]
	type_options = "\n".join(type_options)
	make_property_setter(
		"Dashboard Chart",
		"type",
		"options",
		type_options,
		"Text",
		validate_fields_for_doctype=False
	)

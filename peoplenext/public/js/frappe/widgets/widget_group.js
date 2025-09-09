frappe.widget.WidgetGroup.prototype.add_widget = function add_widget(widget) {
    let widget_object = frappe.widget.make_widget({
        ...widget,
        widget_type: this.type,
        container: this.body,
        height: this.height || null,
        dashboard_filters: this.dashboard_filters,
        options: {
            ...this.options,
            on_delete: (name) => this.on_delete(name),
        },
    });

    this.widgets_list.push(widget_object);
    this.widgets_dict[widget.name] = widget_object;

    return widget_object;
}

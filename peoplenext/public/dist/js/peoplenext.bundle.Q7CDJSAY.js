(() => {
  var __create = Object.create;
  var __defProp = Object.defineProperty;
  var __defProps = Object.defineProperties;
  var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
  var __getOwnPropDescs = Object.getOwnPropertyDescriptors;
  var __getOwnPropNames = Object.getOwnPropertyNames;
  var __getOwnPropSymbols = Object.getOwnPropertySymbols;
  var __getProtoOf = Object.getPrototypeOf;
  var __hasOwnProp = Object.prototype.hasOwnProperty;
  var __propIsEnum = Object.prototype.propertyIsEnumerable;
  var __defNormalProp = (obj, key2, value2) => key2 in obj ? __defProp(obj, key2, { enumerable: true, configurable: true, writable: true, value: value2 }) : obj[key2] = value2;
  var __spreadValues = (a, b) => {
    for (var prop in b || (b = {}))
      if (__hasOwnProp.call(b, prop))
        __defNormalProp(a, prop, b[prop]);
    if (__getOwnPropSymbols)
      for (var prop of __getOwnPropSymbols(b)) {
        if (__propIsEnum.call(b, prop))
          __defNormalProp(a, prop, b[prop]);
      }
    return a;
  };
  var __spreadProps = (a, b) => __defProps(a, __getOwnPropDescs(b));
  var __commonJS = (cb, mod) => function __require() {
    return mod || (0, cb[__getOwnPropNames(cb)[0]])((mod = { exports: {} }).exports, mod), mod.exports;
  };
  var __copyProps = (to, from, except, desc) => {
    if (from && typeof from === "object" || typeof from === "function") {
      for (let key2 of __getOwnPropNames(from))
        if (!__hasOwnProp.call(to, key2) && key2 !== except)
          __defProp(to, key2, { get: () => from[key2], enumerable: !(desc = __getOwnPropDesc(from, key2)) || desc.enumerable });
    }
    return to;
  };
  var __toESM = (mod, isNodeMode, target) => (target = mod != null ? __create(__getProtoOf(mod)) : {}, __copyProps(
    isNodeMode || !mod || !mod.__esModule ? __defProp(target, "default", { value: mod, enumerable: true }) : target,
    mod
  ));

  // ../peoplenext/peoplenext/public/js/frappe/widgets/chart_widget.js
  var require_chart_widget = __commonJS({
    "../peoplenext/peoplenext/public/js/frappe/widgets/chart_widget.js"(exports, module) {
      function oldChartWidgetGetSettings(chart_doc) {
        if (chart_doc) {
          this.chart_doc = chart_doc;
          if (this.chart_doc.chart_type == "Custom") {
            if (frappe.dashboards.chart_sources[this.chart_doc.source]) {
              this.settings = frappe.dashboards.chart_sources[this.chart_doc.source];
              return Promise.resolve();
            } else {
              const method = "frappe.desk.doctype.dashboard_chart_source.dashboard_chart_source.get_config";
              return frappe.xcall(method, { name: this.chart_doc.source }).then((config) => {
                frappe.dom.eval(config);
                this.settings = frappe.dashboards.chart_sources[this.chart_doc.source];
              });
            }
          } else if (this.chart_doc.chart_type == "Report") {
            this.settings = {
              method: "frappe.desk.query_report.run"
            };
            return Promise.resolve();
          } else {
            this.settings = {
              method: "frappe.desk.doctype.dashboard_chart.dashboard_chart.get"
            };
            return Promise.resolve();
          }
        }
      }
      frappe.widget.widget_factory.chart.prototype.get_settings = async function patched_get_settings() {
        const chart_non_dropdown_actions = [];
        const actions_with_doctype_reference = [];
        const chart_dropdown_actions = [];
        const doc2 = frappe.boot.dashboard_chart_map[this.chart_name];
        const chart_doc = doc2;
        if (!doc2) {
          return await oldChartWidgetGetSettings.call(this);
        }
        locals["Dashboard Chart"] = locals["Dashboard Chart"] || {};
        locals["Dashboard Chart"][doc2.name] = doc2;
        if (doc2 == null ? void 0 : doc2.custom_doctype_actions) {
          doc2.custom_doctype_actions.forEach((action2) => {
            actions_with_doctype_reference.push({
              action_name: action2.action,
              display_depends_on: action2.display_depends_on,
              doctype_name: action2.doctype_name,
              label: action2.label,
              dropdown_action: action2.dropdown_action,
              multiple_allowed: action2.multiple,
              no_data_dependency: action2.no_data_dependency
            });
          });
        }
        for (let action_with_doctype_reference of actions_with_doctype_reference) {
          const doctype_meta_actions = frappe.boot.doctype_meta_action_map[action_with_doctype_reference.doctype_name];
          if (!doctype_meta_actions) {
            continue;
          }
          for (let single_action of doctype_meta_actions) {
            if (single_action.action_name === action_with_doctype_reference.action_name) {
              if (action_with_doctype_reference.dropdown_action === 1) {
                chart_dropdown_actions.push({
                  action_name: single_action.action_name,
                  action_endpoint: single_action.action_endpoint,
                  action_payload: single_action.action_payload,
                  script: single_action.script,
                  action_label: action_with_doctype_reference.label,
                  display_depends_on: action_with_doctype_reference.display_depends_on,
                  multiple_allowed: action_with_doctype_reference.multiple_allowed,
                  is_collective_action: single_action.is_collective_action,
                  no_data_dependency: single_action.no_data_dependency
                });
              } else {
                chart_non_dropdown_actions.push({
                  action_name: single_action.action_name,
                  action_endpoint: single_action.action_endpoint,
                  action_payload: single_action.action_payload,
                  script: single_action.script,
                  action_label: action_with_doctype_reference.label,
                  display_depends_on: action_with_doctype_reference.display_depends_on,
                  multiple_allowed: action_with_doctype_reference.multiple_allowed,
                  is_collective_action: single_action.is_collective_action,
                  no_data_dependency: single_action.no_data_dependency
                });
              }
            }
          }
        }
        this.chart_non_dropdown_actions = await chart_non_dropdown_actions;
        this.chart_dropdown_actions = await chart_dropdown_actions;
        return await oldChartWidgetGetSettings.call(this, chart_doc);
      };
      frappe.widget.widget_factory.chart.prototype.get_report_chart_data = function get_report_chart_data(result2) {
        if (this.chart_doc.type == "Table" || this.chart_doc.type == "Map" || this.chart_doc.type == "HTML") {
          return result2;
        }
        if (result2.chart && this.chart_doc.use_report_chart) {
          return result2.chart.data;
        } else {
          let y_fields = [];
          this.chart_doc.y_axis.map((field) => {
            y_fields.push(field.y_field);
          });
          let chart_fields = {
            y_fields,
            x_field: this.chart_doc.x_field,
            chart_type: this.chart_doc.type,
            color: this.chart_doc.color
          };
          let columns2 = result2.columns.map((col) => {
            return frappe.report_utils.prepare_field_from_column(col);
          });
          let data2 = frappe.report_utils.make_chart_options(columns2, result2, chart_fields).data;
          return data2;
        }
      };
      frappe.widget.widget_factory.chart.prototype.render = async function render() {
        var _a, _b;
        if (this.chart_doc.type == "HTML") {
          if (this.chart_doc.type == "HTML")
            this.render_html();
          return;
        }
        let get_data_with_filters_for_chart_type_table = async (that) => {
          if (!$.isEmptyObject(that.dashboard_filters)) {
            for (const [key2, value2] of Object.entries(that.dashboard_filters)) {
              that.filters[key2] = value2;
            }
          }
          const res2 = await frappe.call({
            method: "frappe.desk.query_report.run",
            type: "GET",
            args: {
              report_name: that.chart_doc.report_name,
              filters: that.filters
            }
          });
          let error_msg = res2.exc || res2.message.error;
          if (error_msg) {
            frappe.throw(`Could not fetch data with filters, ${error_msg}`);
            return;
          }
          that.data = res2.message;
          return;
        };
        let setup_dashboard_chart = async () => {
          if (this.chart_doc.type === "Heatmap") {
            this.prepare_chart_object();
          }
          const chart_args = this.get_chart_args();
          if (!this.dashboard_chart) {
            this.dashboard_chart = frappe.utils.make_chart(this.chart_wrapper[0], chart_args);
          } else {
            this.dashboard_chart.update(this.data);
          }
        };
        let noData;
        if (this.chart_doc.type == "Table" || this.chart_doc.type == "Map") {
          await get_data_with_filters_for_chart_type_table(this);
          noData = !((_b = (_a = this == null ? void 0 : this.data) == null ? void 0 : _a.result) == null ? void 0 : _b.length);
        } else {
          noData = !this.data || !Object.keys(this.data).length || !this.data.labels;
        }
        if (noData) {
          this.chart_wrapper.hide();
          this.loading.hide();
          this.$summary && this.$summary.hide();
          this.empty.show();
          this.set_non_dropdown_actions_on_chart();
        } else {
          this.loading.hide();
          this.empty.hide();
          this.chart_wrapper.show();
          if (!["Table", "Map", "Horizontal Bar", "Progress Bar"].includes(this.chart_doc.type)) {
            this.chart_doc.document_type = await this.get_source_doctype();
            if (this.chart_doc.document_type) {
              frappe.model.with_doctype(this.chart_doc.document_type, setup_dashboard_chart);
            } else {
              setup_dashboard_chart();
            }
          }
          this.chart_doc.type == "Heatmap" && this.render_heatmap_legend();
          this.chart_doc.type == "Table" && this.get_report_settings().then(() => this.render_datatable());
          this.chart_doc.type == "Horizontal Bar" && this.render_horizontal_bar();
          this.chart_doc.type == "Progress Bar" && this.render_progress_bar();
        }
      };
      frappe.widget.widget_factory.chart.prototype.setup_filter_button = function setup_filter_button() {
        if (this.in_customize_mode)
          return;
        this.is_document_type = this.chart_doc.chart_type !== "Report" && this.chart_doc.chart_type !== "Custom";
        this.filter_button = $(
          `<div class="filter-chart btn btn-xs pull-right">
            ${frappe.utils.icon("filter", "sm")}
        </div>`
        );
        this.filter_button.appendTo(this.action_area);
        if (this.is_document_type) {
          if (this.filter_group) {
            this.filters = this.filter_group.get_filters();
          }
          this.create_filter_group_and_add_filters();
        } else {
          this.set_dashboard_filters_for_chart();
          this.filter_button.on("click", () => {
            let fields;
            frappe.dashboard_utils.get_filters_for_chart_type(this.chart_doc).then((filters) => {
              if (!this.is_document_type) {
                if (!filters) {
                  fields = [
                    {
                      fieldtype: "HTML",
                      options: __("No Filters Set")
                    }
                  ];
                } else {
                  fields = filters.filter((df) => df.fieldname).map((df) => {
                    Object.assign(df, df.dashboard_config || {});
                    return df;
                  });
                }
              } else {
                fields = [
                  {
                    fieldtype: "HTML",
                    fieldname: "filter_area"
                  }
                ];
              }
              this.setup_filter_dialog(fields);
            });
          });
        }
      };
      frappe.widget.widget_factory.chart.prototype.set_dashboard_filters_for_chart = function set_dashboard_filters_for_chart() {
        if (!$.isEmptyObject(this.dashboard_filters)) {
          for (let key2 in this.dashboard_filters) {
            if (this.dashboard_filters.hasOwnProperty(key2)) {
              this.filters[key2] = this.dashboard_filters[key2];
            }
          }
        }
        return;
      };
      frappe.widget.widget_factory.chart.prototype.setup_filter_dialog = function setup_filter_dialog(fields) {
        let me = this;
        let dialog2 = new frappe.ui.Dialog({
          title: __("Set Filters for {0}", [this.chart_doc.chart_name]),
          fields,
          primary_action: function() {
            let values = this.get_values();
            if (values) {
              this.hide();
              me.filters = values;
              me.set_dashboard_filters_for_chart();
              me.save_chart_config_for_user({ filters: me.filters });
              me.fetch_and_update_chart();
              me.set_filter_values(me.filters);
              me.save_chart_config_for_user({
                filters: me.filters
              });
              me.refresh();
            }
          },
          primary_action_label: "Set"
        });
        dialog2.show();
        if (this.chart_doc.chart_type == "Report") {
          frappe.query_report = new frappe.views.QueryReport({ filters: dialog2.fields_list });
          frappe.query_reports[this.chart_doc.report_name].onload && frappe.query_reports[this.chart_doc.report_name].onload(frappe.query_report);
        }
        dialog2.set_values(this.filters);
      };
      frappe.widget.widget_factory.chart.prototype.set_filter_values = function set_filter_values(filters) {
        let chart_filters = localStorage.getItem("dashboard_chart_filters");
        if ($.isEmptyObject(chart_filters)) {
          chart_filters = /* @__PURE__ */ new Map();
          chart_filters[frappe.dashboard.dashboard_name] = {};
        } else {
          chart_filters = JSON.parse(chart_filters);
          if ($.isEmptyObject(chart_filters[frappe.dashboard.dashboard_name])) {
            chart_filters[frappe.dashboard.dashboard_name] = {};
          }
        }
        if ($.isEmptyObject(filters)) {
          filters = {};
        }
        if (this.chart_doc.show_filters_on_chart) {
          this.render_filters(filters);
        }
        chart_filters[frappe.dashboard.dashboard_name][this.chart_doc.name] = filters;
        localStorage.setItem("dashboard_chart_filters", JSON.stringify(chart_filters));
      };
      frappe.widget.widget_factory.chart.prototype.render_filters = function render_filters(filters) {
        const colors = [
          "green",
          "cyan",
          "blue",
          "orange",
          "yellow",
          "grey",
          "red",
          "pink",
          "purple",
          "light-blue"
        ];
        let filtersHTML = "";
        const divHeight = this.widget[0].getBoundingClientRect().height;
        const paddingFactor = 0.02;
        const borderRadiusFactor = 0.02;
        const minHeightFactor = 0.02;
        const marginLeftFactor = 0.01;
        const fontSizeFactor = 0.028;
        const padding = divHeight * paddingFactor;
        const borderRadius = divHeight * borderRadiusFactor;
        const minHeight = divHeight * minHeightFactor;
        const marginLeft = divHeight * marginLeftFactor;
        const fontSize = divHeight * fontSizeFactor;
        for (let key2 of Object.keys(filters)) {
          let keyLength = key2.toString().length;
          let index = keyLength % colors.length;
          filtersHTML += `
                    <div
                            class="
                            flex indicator-pill no-indicator-dot ellipsis chart-filterbox-content
                            ${colors[index]}
                            "style="border: 1px solid #ccc; padding: ${padding}px; border-radius: ${borderRadius}px; min-height: ${minHeight}px; display: inline-flex; align-items: center; font-size: ${fontSize}px">
                            ${frappe.unscrub(key2)}:&nbsp;<strong>${filters[key2]}</strong>
<span class="close chart-filterbox-close" filter-key="${key2}" style="margin-left: ${marginLeft}px; line-height: 2; vertical-align: middle; font-size: 30px">
                                    \xD7
                            </span>
                    </div>

            `;
        }
        if (this.widget.find(".chart-filterbox").length === 0) {
          this.widget.find(".widget-control").append('<div class="chart-filterbox"></div>');
        }
        this.widget.find(".chart-filterbox").html(filtersHTML);
        this.widget.find(".chart-filterbox-content").click((e) => {
          this.filter_button.click();
        });
        this.widget.find(".chart-filterbox-close").click((e) => {
          var _a;
          const keyToDrop = (_a = e.currentTarget.attributes["filter-key"]) == null ? void 0 : _a.value;
          if (keyToDrop) {
            delete this.filters[keyToDrop];
            this.save_chart_config_for_user({
              filters: this.filters
            });
            this.set_filter_values(this.filters);
            this.refresh();
            e.stopPropagation();
          }
        });
        this.widget.find(".chart-filterbox-content").on("mouseover", (event) => {
          $(event.currentTarget).css("cursor", "pointer");
          $(event.currentTarget).css("border", "none");
        });
        this.widget.find(".chart-filterbox-content").on("mouseout", (event) => {
          $(event.currentTarget).css("cursor", "default");
          $(event.currentTarget).css("border", "1px solid #ccc");
        });
      };
      frappe.widget.widget_factory.chart.prototype.getCheckedRows = function getCheckedRows() {
        var _a, _b;
        let selectedRows = (_b = (_a = this.datatable) == null ? void 0 : _a.rowmanager) == null ? void 0 : _b.getCheckedRows();
        if (!selectedRows || selectedRows.length < 1) {
          return [];
        } else {
          let selectedRowsData2 = selectedRows.map((index) => {
            return this.datatable.options.data[parseInt(index)];
          });
          return selectedRowsData2;
        }
      };
      frappe.widget.widget_factory.chart.prototype.refresh_dashboard = function refresh_dashboard() {
        let dashboard = window.current_dashboard;
        dashboard.container.empty();
        dashboard.refresh();
      };
      frappe.widget.widget_factory.chart.prototype.run_script = async function run_script(data) {
        let self = this;
        if (typeof data == "string") {
          data = JSON.parse(data);
        }
        try {
          eval(data);
        } catch (error) {
          console.error(error);
        }
      };
      frappe.widget.widget_factory.chart.prototype.make_action_call = async function make_action_call(endpoint, data2, type) {
        let self2 = this;
        if (typeof data2 == "string") {
          data2 = JSON.parse(data2);
        }
        let project_status_style = data2.project_status_style || {};
        const res2 = await frappe.call(
          endpoint,
          {
            "method": data2.method,
            "params": data2.params,
            "options": data2.options,
            "freeze": true,
            "freeze_message": "Loading"
          }
        );
        if (res2.exc || res2.message.error) {
          let error_msg = res2.exc || res2.message.error;
          frappe.throw(`Some error occured, ${error_msg}`);
          return;
        }
        if (type === "navigate") {
          frappe.model.sync(res2.message);
          frappe.set_route("Form", res2.message.doctype, res2.message.name);
        } else if (type === "create") {
          if ($.isArray(res2.message)) {
            await this.refresh_dashboard();
            url = window.location.origin + "/app/";
            let doctype_refs = [];
            for (let i2 = 0; i2 < res2.message.length; i2++) {
              doctype_refs.push(await `<a href='${url + res2.message[i2].doctype.toLowerCase().replace(" ", "-") + "/" + res2.message[i2].name}'>${res2.message[i2].name}</a>`);
            }
            await frappe.msgprint(`${res2.message[0].doctype} ${doctype_refs.join(", ")} Created!`);
          } else {
            await this.refresh_dashboard();
            url = window.location.origin + "/app/";
            let doctype_ref = await `<a href='${url + res2.message.doctype.toLowerCase().replace(" ", "-") + "/" + res2.message.name}'>${res2.message.name}</a>`;
            await frappe.msgprint(`${res2.message.doctype} ${doctype_ref} Created!`);
          }
        } else if (type === "update") {
          await this.refresh_dashboard();
          if (res2.message.doctype) {
            url = window.location.origin + "/app/";
            let doctype_ref = await `<a href='${url + res2.message.doctype.toLowerCase().replace(" ", "-") + "/" + res2.message.name}'>${res2.message.name}</a>`;
            await frappe.msgprint(`${res2.message.doctype} ${doctype_ref} Updated!`);
          }
        } else if (type === "project_status") {
          let show_task_list2 = function(d, data3) {
            let p_name = d.message.project_name;
            let d_to_show = `
                <h4 style="color:Grey;text-align:center;">Task Status</h4>
                <h5 style="color:Grey;text-align:center;">${p_name}</h5>
            `;
            let header = `
                <table class="table table-bordered table-striped" style="font-size: small;">
                    <tr>
                        <th>Task Name</th>
                        <th>Progress</th>
                    </tr>
            `;
            let task_list = d.message.task_list;
            let index = 0;
            for (index in task_list) {
              d_to_show = d_to_show + "<tr><td>" + task_list[index].subject + `</td><td>
                <div style="padding:10px;">
                    <div class="progress">
                        <div class="progress-bar progress-bar-striped progress-bar-animated bg-success" role="progressbar" aria-valuenow="${task_list[index].progress}" aria-valuemin="0" aria-valuemax="100" style="width: ${task_list[index].progress}%">
                        </div>
                    </div>
                </div>
                </td>	</tr>`;
            }
            let footer = `
                <button id="close_project" class = "btn btn-primary btn-sm primary-action" style="${project_status_style.close_project}"> Close Console</button>&nbsp&nbsp

                <button id="proj_update" class = "btn btn-default btn-sm" style="${project_status_style.update_project_task}">Update Tasks</button>

                <button id="exceptional_closure" class = "btn btn-default btn-sm" style="color: red;${project_status_style.exceptional_closure}">Exceptional Closure</button>
            `;
            d_to_show = header + d_to_show + "</table>" + footer;
            var dialog2 = frappe.msgprint(d_to_show);
            setTimeout(() => {
              $("#close_project")[0].addEventListener("click", () => {
                frappe.call({
                  "method": "exe.exe_projects.utils.exe_project.close_project",
                  "args": {
                    status: data3.project_status
                  }
                }).then((res3) => {
                  if (res3.message) {
                    if (res3.message.status == "Closed") {
                      frappe.show_alert({
                        indicator: "green",
                        message: __("Project Closed")
                      });
                    } else {
                      frappe.show_alert({
                        indicator: "red",
                        message: __(`${res3.message.message}`)
                      });
                    }
                  }
                  self2.refresh_dashboard();
                });
              });
              $("#exceptional_closure")[0].addEventListener("click", () => {
                dialog2.hide();
                frappe.prompt(
                  [
                    {
                      fieldname: "reason",
                      fieldtype: "Data",
                      label: "Reason",
                      reqd: true
                    }
                  ],
                  (values) => {
                    var reason = values.reason;
                    frappe.call({
                      "method": "exe.exe_projects.utils.exe_project.exceptional_project_closure",
                      "args": {
                        reason
                      }
                    }).then((res3) => {
                      if (res3.message) {
                        frappe.show_alert({
                          indicator: res3.message.status,
                          message: __(res3.message.message)
                        });
                      }
                      self2.refresh_dashboard();
                    });
                  },
                  "Enter Exceptional Closure Reason",
                  "Confirm"
                );
              });
              $("#proj_update")[0].addEventListener("click", () => {
                frappe.call({
                  "method": "exe.exe_projects.utils.exe_project.update_progress_wrapper"
                }).then(() => {
                  frappe.show_alert({
                    indicator: "green",
                    message: __("Project Status update Started")
                  });
                });
              });
            }, 1e3);
          };
          var show_task_list = show_task_list2;
          show_task_list2(res2, data2);
        }
      };
      frappe.widget.widget_factory.chart.prototype.trigger_actions_on_click = function trigger_actions_on_click(action) {
        let selectedRowsData = this.getCheckedRows();
        if (!action.multiple_allowed) {
          if (selectedRowsData.length > 1) {
            frappe.throw("Multi-selection is not allowed on this action!");
            return;
          }
        }
        if (action.no_data_dependency) {
          let parsed_action_payload, evaled_action_payload;
          try {
            evaled_action_payload = eval("`" + action.action_payload + "`");
            parsed_action_payload = JSON.parse(evaled_action_payload);
          } catch (e) {
            frappe.throw(`Some error occured, ${e}`);
            return;
          }
          if (parsed_action_payload.options.type == "script") {
            eval(action.script);
          } else
            this.make_action_call(`${action.action_endpoint}`, evaled_action_payload, parsed_action_payload.options.type);
        } else if (action.is_collective_action) {
          if (selectedRowsData.length <= 0) {
            frappe.throw("Please select an option!");
            return;
          }
          let docs = [];
          selectedRowsData.forEach((data2) => {
            docs.push(data2.name);
          });
          docs = JSON.stringify(docs);
          let parsed_action_payload, evaled_action_payload;
          try {
            evaled_action_payload = eval("`" + action.action_payload + "`");
            parsed_action_payload = JSON.parse(evaled_action_payload);
          } catch (e) {
            frappe.throw(`Some error occured, ${e}`);
            return;
          }
          if (parsed_action_payload.options.type == "script") {
            eval(action.script);
          } else {
            this.make_action_call(`${action.action_endpoint}`, evaled_action_payload, parsed_action_payload.options.type);
          }
        } else if (!action.is_collective_action) {
          let parsed_action_payload;
          try {
            parsed_action_payload = JSON.parse(action.action_payload);
          } catch (e) {
            frappe.throw(`Some error occured, ${e}`);
            return;
          }
          if (selectedRowsData.length > 0) {
            if (parsed_action_payload.options.type == "script") {
              eval(action.script);
            } else {
              selectedRowsData.forEach((doc) => {
                if (!action.action_endpoint) {
                  frappe.throw("No endpoint found for the action!");
                  return;
                }
                if (!action.action_payload) {
                  frappe.throw("No Payload found for the action!");
                  return;
                }
                if (parsed_action_payload.options.dialog_fields) {
                  let chart_obj = this;
                  let dialog = new frappe.ui.Dialog({
                    fields: parsed_action_payload.options.dialog_fields,
                    primary_action_label: parsed_action_payload.options.primary_action_label,
                    primary_action: function() {
                      let dialog_values = dialog.get_values();
                      try {
                        parsed_action_payload_with_js_vars = JSON.parse(eval("`" + action.action_payload + "`"));
                      } catch (e) {
                        frappe.throw(`Some error occured, ${e}`);
                        return;
                      }
                      chart_obj.make_action_call(`${action.action_endpoint}`, parsed_action_payload_with_js_vars, parsed_action_payload.options.type);
                      dialog.hide();
                      return;
                    }
                  });
                  dialog.show();
                } else if (!parsed_action_payload.options.dialog_fields) {
                  parsed_action_payload = JSON.parse(eval("`" + action.action_payload + "`"));
                  this.make_action_call(`${action.action_endpoint}`, parsed_action_payload, parsed_action_payload.options.type);
                  return;
                }
              });
            }
          } else if (selectedRowsData.length <= 0) {
            frappe.throw("Please select an option!");
            return;
          }
        }
      };
      frappe.widget.widget_factory.chart.prototype.set_non_dropdown_actions_on_chart = function set_non_dropdown_actions_on_chart() {
        this.chart_non_dropdown_actions.forEach((action) => {
          let action_button;
          if (action.display_depends_on) {
            try {
              if (eval(action.display_depends_on)) {
                action_button = $(`<button class="btn btn-primary" action-name="${action.action_name}" style="margin:2px">${action.action_label}</button>`).appendTo(this.$custom_div);
              }
            } catch (error) {
              console.log(error);
            }
          } else {
            action_button = $(`<button class="btn btn-primary" action-name="${action.action_name}" style="margin:2px">${action.action_label}</button>`).appendTo(this.$custom_div);
          }
          if (action_button)
            action_button.click(() => {
              this.trigger_actions_on_click(action);
            });
        });
      };
      frappe.widget.widget_factory.chart.prototype.set_dropdown_actions_on_chart = function set_dropdown_actions_on_chart(actions2) {
        if (this.chart_dropdown_actions) {
          this.chart_dropdown_actions.forEach((chart_dropdown_action) => {
            actions2.push({
              label: chart_dropdown_action.action_label,
              action: chart_dropdown_action.action_name,
              handler: () => {
                this.trigger_actions_on_click(chart_dropdown_action);
              }
            });
          });
        }
      };
      frappe.widget.widget_factory.chart.prototype.set_custom_dropdown_actions_on_chart = function set_custom_dropdown_actions_on_chart(actions) {
        if (this.chart_doc.custom_grid_action) {
          this.chart_doc.custom_grid_action.forEach((custom_dropdown_action) => {
            actions.push({
              label: custom_dropdown_action.label,
              action: `action-${custom_dropdown_action.label}`,
              handler: () => {
                let selectedRowsData = this.getCheckedRows();
                if (selectedRowsData.length < 1) {
                  frappe.throw("Please select a row to perform action on it!");
                } else {
                  this.selectedRowsData = selectedRowsData;
                  eval(custom_dropdown_action.script);
                }
              }
            });
          });
        }
      };
      frappe.widget.widget_factory.chart.prototype.prepare_chart_actions = function prepare_chart_actions() {
        let actions2 = [
          {
            label: __("Refresh"),
            action: "action-refresh",
            handler: () => {
              delete this.dashboard_chart;
              this.make_chart();
            }
          },
          {
            label: __("Edit"),
            action: "action-edit",
            handler: () => {
              frappe.set_route("Form", "Dashboard Chart", this.chart_doc.name);
            }
          },
          {
            label: __("Reset Chart"),
            action: "action-reset",
            handler: () => {
              this.reset_chart();
              delete this.dashboard_chart;
              this.make_chart();
            }
          }
        ];
        this.set_custom_dropdown_actions_on_chart(actions2);
        this.set_dropdown_actions_on_chart(actions2);
        if (this.chart_doc.document_type) {
          actions2.push({
            label: __("{0} List", [this.chart_doc.document_type]),
            action: "action-list",
            handler: () => {
              frappe.set_route("List", this.chart_doc.document_type);
            }
          });
        } else if (this.chart_doc.chart_type === "Report") {
          actions2.push({
            label: __("{0} Report", [this.chart_doc.report_name]),
            action: "action-list",
            handler: () => {
              frappe.set_route("query-report", this.chart_doc.report_name, this.filters);
            }
          });
        }
        this.set_chart_actions(actions2);
      };
      frappe.widget.widget_factory.chart.prototype.render_datatable = async function render_datatable() {
        var _a;
        let data2 = this.data.result;
        let columns2 = this.data.columns.filter((col) => !col.hidden);
        if (this.datatable) {
          this.$report.empty();
          this.chart_wrapper.empty();
          this.datatable = null;
        }
        this.$custom_div.empty();
        this.set_non_dropdown_actions_on_chart();
        this.$report = $('<div class="report-wrapper"></div>').appendTo(this.chart_wrapper);
        if (this.datatable && this.datatable.options && this.datatable.options.showTotalRow === ((_a = this.raw_data) == null ? void 0 : _a.add_total_row)) {
          this.datatable.options.treeView = this.tree_report;
          this.datatable.refresh(data2, columns2);
        } else {
          columns2 = this.prepare_columns(columns2);
          let datatable_options = {
            columns: columns2,
            data: data2,
            checkboxColumn: true,
            inlineFilters: true,
            language: frappe.boot.lang,
            translations: frappe.utils.datatable.get_translations(),
            treeView: false,
            layout: "fluid",
            cellHeight: 33,
            showTotalRow: 0,
            direction: frappe.utils.is_rtl() ? "rtl" : "ltr",
            hooks: {
              columnTotal: frappe.utils.report_column_total
            }
          };
          if (this.report_settings.get_datatable_options) {
            datatable_options = this.report_settings.get_datatable_options(datatable_options);
          }
          this.datatable = new DataTable(this.$report[0], datatable_options);
        }
        if (typeof this.report_settings.initial_depth == "number") {
          this.datatable.rowmanager.setTreeDepth(this.report_settings.initial_depth);
        }
        if (this.report_settings.after_datatable_render) {
          this.report_settings.after_datatable_render(this.datatable);
        }
        $(document).ready(function() {
          $(".datatable").css("margin-top", "10px");
        });
        this.post_datatable_render();
      };
      frappe.widget.widget_factory.chart.prototype.post_datatable_render = function post_datatable_render() {
        frappe.db.get_value("Report", { "name": this.chart_doc.report_name }, ["formatting_json"]).then((res2) => {
          if (!(res2.exc && res2.message.error)) {
            if (res2.message.formatting_json) {
              const formatting_json = JSON.parse(res2.message.formatting_json);
              const records2 = this.datatable.datamanager.data;
              const cols_indexes = get_cols_indexes(this.datatable.datamanager);
              for (let r_idx = 0; r_idx < records2.length; r_idx++) {
                formatting_json.forEach((json_data) => {
                  let isValid = validateConditions(records2[r_idx], json_data.condition, Object.keys(json_data.condition)[0]);
                  if (isValid) {
                    this.apply_conditional_formatting_on_datatable(json_data.action, r_idx, cols_indexes);
                  }
                });
              }
            }
          }
        });
        if (this.chart_doc.after_render_script) {
          if (!this._after_render) {
            this._after_render = eval(`
(me) => {
    ${this.chart_doc.after_render_script}
}
            `);
          }
          this._after_render(this);
        }
      };
      function get_cols_indexes(datamanager) {
        let columns2 = datamanager.columns;
        let col;
        let cols_indexes = {};
        for (let i2 = 0; i2 < columns2.length; i2++) {
          col = columns2[i2];
          if (col.fieldname !== void 0) {
            cols_indexes[col.fieldname] = i2;
          }
        }
        return cols_indexes;
      }
      function validateConditions(data, condition, operator) {
        if (Array.isArray(condition[operator])) {
          let records = condition[operator];
          let bool = operator === "and" ? true : false;
          let left_val, right_val, operand, expr;
          for (let i = 0; i < records.length; i++) {
            let record = records[i];
            let key = record[0];
            left_val = data[key];
            if (left_val == "") {
              continue;
            }
            operand = record[1];
            right_val = record[2];
            if ($.type(left_val) === "string" && $.type(right_val) === "string") {
              expr = JSON.stringify(left_val) + record[1] + JSON.stringify(right_val);
            } else {
              expr = data[key].toString() + record[1] + record[2].toString();
            }
            let result = eval(`${expr}`);
            bool = operator === "and" ? bool && result : bool || result;
          }
          return bool;
        } else if (!$.isEmptyObject(condition[operator])) {
          let or_result = validateConditions(data, condition[operator], "or");
          if (or_result) {
            or_result = or_result;
          }
          let and_result = validateConditions(data, condition[operator], "and");
          if (and_result) {
            and_result = and_result;
          }
          if (and_result !== void 0 && or_result !== void 0) {
            let res2 = operator === "and" ? and_result && or_result : and_result || or_result;
            return res2;
          }
          if (or_result === void 0) {
            return and_result;
          }
          if (and_result === void 0) {
            return or_result;
          }
        } else
          return void 0;
      }
      frappe.widget.widget_factory.chart.prototype.apply_conditional_formatting_on_datatable = function apply_conditional_formatting_on_datatable(actionable_cols, rowIndex, cols_indexes) {
        for (const [col, color] of Object.entries(actionable_cols)) {
          this.datatable.style.setStyle(`.dt-cell--${cols_indexes[col]}-${rowIndex}`, { backgroundColor: `${color} !important` });
        }
      };
      frappe.widget.widget_factory.chart.prototype.render_html = async function render_html() {
        let html_script;
        try {
          eval(this.chart_doc.custom_html_script);
          if (html_script instanceof Promise) {
            html_script = await html_script;
          }
        } catch (error) {
          console.error(error);
          html_script = `${this.chart_doc.custom_html_script}`;
        }
        if (!html_script) {
          html_script = "<div></div>";
        }
        this.$html = $(`${html_script}`).appendTo(this.chart_wrapper);
        html_action = $(`<div class="card-actions" style="padding:10px;"></div>`);
        this.chart_non_dropdown_actions.forEach((action) => {
          let action_button;
          if (action.display_depends_on) {
            try {
              if (eval(action.display_depends_on)) {
                action_button = $(`<button class="btn btn-primary" action-name="${action.action_name}" style="margin:2px">${action.action_label}</button>`).appendTo(html_action);
              }
            } catch (error) {
              console.log(error);
            }
          } else {
            action_button = $(`<button class="btn btn-primary" action-name="${action.action_name}" style="margin:2px">${action.action_label}</button>`).appendTo(html_action);
          }
          if (action_button) {
            action_button.click(() => {
              this.trigger_actions_on_click(action);
            });
          }
        });
        this.$html_action = html_action.appendTo(this.chart_wrapper);
        this.loading.hide();
        this.empty.hide();
        this.head.hide();
        this.chart_wrapper.show();
        this.widget.css({
          "padding": "0",
          "height": "auto",
          "min-height": "50px"
        });
      };
      frappe.widget.widget_factory.chart.prototype.get_report_settings = function get_report_settings() {
        return new Promise((resolve, reject) => {
          if (frappe.query_reports[this.chart_doc.report_name]) {
            this.report_settings = frappe.query_reports[this.chart_doc.report_name];
            resolve();
          } else {
            frappe.xcall("frappe.desk.query_report.get_script", {
              report_name: this.chart_doc.report_name
            }).then((settings) => {
              frappe.dom.eval(settings.script || "");
              frappe.after_ajax(() => {
                this.report_settings = this.get_local_report_settings(
                  settings.custom_report_name
                );
                this.report_settings.html_format = settings.html_format;
                this.report_settings.execution_time = settings.execution_time || 0;
                frappe.query_reports[this.chart_doc.report_name] = this.report_settings;
                if (this.report_doc.filters && !this.report_settings.filters) {
                  this.report_settings.filters = this.report_doc.filters;
                }
                resolve();
              });
            }).catch(reject);
          }
        });
      };
      frappe.widget.widget_factory.chart.prototype.prepare_columns = function prepare_columns(columns) {
        return columns.map((column) => {
          column = frappe.report_utils.prepare_field_from_column(column);
          const format_cell = (value2, row2, column2, data2) => {
            if (column2.isHeader && !data2 && this.data) {
              let index = 1;
              if (this.report_settings.get_datatable_options) {
                let datatable = this.report_settings.get_datatable_options({});
                if (datatable && datatable.checkboxColumn)
                  index = 2;
              }
              if (column2.colIndex === index && !value2) {
                value2 = "Total";
                column2 = { fieldtype: "Data" };
              } else if (in_list(["Currency", "Float"], column2.fieldtype)) {
                data2 = this.data[0];
              }
            }
            return frappe.format(
              value2,
              column2,
              { for_print: false, always_show_decimals: true },
              data2
            );
          };
          let compareFn = null;
          if (column.fieldtype === "Date") {
            compareFn = (cell, keyword) => {
              if (!cell.content)
                return null;
              if (keyword.length !== "YYYY-MM-DD".length)
                return null;
              const keywordValue = frappe.datetime.user_to_obj(keyword);
              const cellValue = frappe.datetime.str_to_obj(cell.content);
              return [+cellValue, +keywordValue];
            };
          }
          return Object.assign(column, {
            id: column.fieldname,
            name: column.label,
            width: parseInt(column.width) || null,
            editable: false,
            compareValue: compareFn,
            format: (value, row, column, data) => {
              this._table_formatters = this._table_formatters || [];
              if (this.chart_doc.table_formatter) {
                let formatter = this._table_formatters[column.fieldname];
                if (!formatter) {
                  for (let formatter_row of this.chart_doc.table_formatter) {
                    if (formatter_row.fieldname === column.fieldname) {
                      formatter = eval(`
(value, row, column, data, me) => {
    ${formatter_row.formatter}
}
                                `);
                      break;
                    }
                  }
                  if (!formatter) {
                    formatter = (value2, row2, column2, data2, me) => {
                      if (me.report_settings.formatter) {
                        return this.report_settings.formatter(
                          value2,
                          row2,
                          column2,
                          data2,
                          format_cell
                        );
                      }
                      return format_cell(value2, row2, column2, data2);
                    };
                  }
                  this._table_formatters[column.fieldname] = formatter;
                }
                return formatter(value, row, column, data, this);
              }
            }
          });
        });
      };
      frappe.widget.widget_factory.chart.prototype.fetch_and_update_chart = function fetch_and_update_chart() {
        this.args = {
          timespan: this.selected_timespan || this.chart_settings.timespan,
          time_interval: this.selected_time_interval || this.chart_settings.time_interval,
          from_date: this.selected_from_date || this.chart_settings.from_date,
          to_date: this.selected_to_date || this.chart_settings.to_date,
          heatmap_year: this.selected_heatmap_year || this.chart_settings.heatmap_year
        };
        this.fetch(this.filters, true, this.args).then((data2) => {
          if (this.chart_doc.chart_type == "Report") {
            this.report_result = data2;
            this.summary = data2.report_summary;
            data2 = this.get_report_chart_data(data2);
          }
          this.update_chart_object();
          this.data = data2;
          delete this.dashboard_chart;
          this.render();
        });
      };
      frappe.widget.widget_factory.chart.prototype.setup_container = function setup_container() {
        this.body.empty();
        if (this.chart_doc.type == "Heatmap") {
          this.setup_heatmap_container();
        }
        this.$custom_div = $('<div class="custom-div-for-buttons" style="display:flex; justify-content:right"></div>').appendTo(this.body);
        this.loading = $(
          `<div class="chart-loading-state text-muted" style="height: ${this.height}px;">${__(
            "Loading..."
          )}</div>`
        );
        this.loading.appendTo();
        this.empty = $(
          `<div class="chart-loading-state text-muted" style="height: ${this.height}px;">${__(
            "No Data"
          )}</div>`
        );
        this.empty.hide().appendTo(this.body);
        this.chart_wrapper = $(`<div></div>`);
        this.chart_wrapper.appendTo(this.body);
        this.$heatmap_legend = null;
        this.set_chart_title();
      };
      frappe.widget.widget_factory.chart.prototype.start_map_render = function start_map_render() {
        let data2 = this.data.result;
        if (data2) {
          frappe.run_serially([
            () => this.setup_map_container(),
            () => this.load_map(data2)
          ]);
        }
      };
      frappe.widget.widget_factory.chart.prototype.setup_map_container = function setup_map_container() {
        this.body.empty();
        this.loading = $(
          `<div class="chart-loading-state text-muted" style="height: ${this.height}px;">${__(
            "Loading..."
          )}</div>`
        );
        this.loading.appendTo(this.body);
        this.empty = $(
          `<div class="chart-loading-state text-muted" style="height: ${this.height}px;">${__(
            "No Data"
          )}</div>`
        );
        this.empty.hide().appendTo(this.body);
        this.chart_wrapper = $(`<div class="map-container"></div>`);
        this.chart_wrapper.appendTo(this.body);
        this.$heatmap_legend = null;
        this.set_chart_title();
      };
      frappe.widget.widget_factory.chart.prototype.load_map = async function load_map(records2) {
      };
      async function load_d3() {
        if (window.__d3_loaded) {
          return;
        }
        await $.getScript("https://d3js.org/d3.v6.js");
        window.__d3_loaded = true;
      }
      function find_charts_max_dimensions(data2, factor) {
        let max_width = 0, max_height = 0, calculated_width, calculated_height;
        const keys = Object.keys(data2);
        keys.forEach((d) => {
          let record2 = data2[d];
          calculated_width = Math.floor(Number(record2.x) * factor) + Math.floor(Number(record2.width) * factor);
          calculated_height = Math.floor(Number(record2.y) * factor) + Math.floor(Number(record2.height) * factor);
          if (calculated_width > max_width) {
            max_width = calculated_width;
          }
          if (calculated_height > max_height) {
            max_height = calculated_height;
          }
        });
        return {
          width: max_width,
          height: max_height
        };
      }
      function get_rounded_value(value2, factor) {
        let quotient = Number(value2) / Number(factor);
        quotient = Math.round(quotient);
        return quotient * factor;
      }
      function get_transformed_data_for_horizontal_bar(data2) {
        let transformed_data = [];
        if (data2.labels.length !== data2.datasets[0].values.length) {
          frappe.throw("The number of labels does not match the number of data points in the dataset. Please check your data.");
        }
        for (let idx = 0; idx < data2.labels.length; idx++) {
          let result2 = /* @__PURE__ */ new Map();
          let label = data2.labels[idx];
          for (let idx1 = 0; idx1 < data2.datasets.length; idx1++) {
            let valueName = data2.datasets[idx1].name;
            let value2 = data2.datasets[idx1].values[idx];
            result2.set(valueName, value2);
          }
          transformed_data.push({
            label,
            value: data2.datasets[0].values[idx],
            tooltipData: result2
          });
        }
        transformed_data.sort((a, b) => a.label > b.label ? 1 : b.label > a.label ? -1 : 0);
        return transformed_data;
      }
      frappe.widget.widget_factory.chart.prototype.render_horizontal_bar = async function render_horizontal_bar() {
        function lighten(hex, percent) {
          return "#" + hex.replace(/^#/, "").replace(
            /../g,
            (c) => (0 | (1 << 8) + parseInt(c, 16) + (255 - parseInt(c, 16)) * (percent / 100)).toString(16).slice(1)
          );
        }
        this.chart_wrapper.empty();
        await load_d3();
        const chartSettings = this.get_chart_args();
        const barColor = chartSettings.colors[0] || "#0055a4";
        const lightenColor = lighten(barColor, 20);
        const transformed_data = get_transformed_data_for_horizontal_bar(this.data);
        const data2 = transformed_data;
        const $chart = this.chart_wrapper[0];
        $(this.chart_wrapper).css("position", "relative");
        const chart_dimensions = $chart.getBoundingClientRect();
        const container_height = this.widget[0].getBoundingClientRect().height;
        const margin_percentage = {
          top: 0.07,
          right: 0.1,
          bottom: 0.07,
          left: 0.15
        };
        const margin = {
          top: container_height * margin_percentage.top,
          right: chart_dimensions.width * margin_percentage.right,
          bottom: container_height * margin_percentage.bottom,
          left: chart_dimensions.width * margin_percentage.left
        };
        const relative_height = container_height * 0.85;
        const relative_width = chart_dimensions.width;
        const width = relative_width - margin.left - margin.right;
        const height = relative_height - margin.top - margin.bottom;
        const constantBarHeight = 18;
        const barSpacing = 15;
        const totalBarsHeight = data2.length * (constantBarHeight + barSpacing) - barSpacing;
        const svgHeight = Math.max(height, totalBarsHeight) + margin.top + margin.bottom;
        const svg = d3.select($chart).append("svg").attr("width", width + margin.left + margin.right).attr("height", svgHeight).append("g").attr("transform", `translate(${margin.left}, ${margin.top})`);
        const x = d3.scaleLinear().domain([0, d3.max(data2, (d) => d.value)]).range([0, width]);
        const y = d3.scalePoint().domain(data2.map((d) => d.label)).range([0, Math.max(height, totalBarsHeight)]).padding(0.5);
        svg.append("g").attr("class", "grid").attr("transform", `translate(0,${Math.max(height, totalBarsHeight)})`).call(
          d3.axisBottom(x).tickSize(-Math.max(height, totalBarsHeight)).tickFormat("")
        ).selectAll(".tick line").style("stroke", "#e0e0e0").style("stroke-opacity", 0.7);
        svg.select(".grid .domain").remove();
        const tooltip = d3.select($chart).append("div").style("position", "absolute").style("visibility", "hidden").style("background-color", "white").style("color", "black").style("border", "1px solid grey").style("border-radius", "8px").style("padding", "10px 15px").style("font-size", "14px").style("box-shadow", "0 4px 10px rgba(0, 0, 0, 0.2)").style("opacity", "0").style("transition", "opacity 0.3s ease, transform 0.2s ease").style("pointer-events", "none").style("z-index", "1000");
        const cornerRadius = 10;
        svg.selectAll(".bar").data(data2).enter().append("rect").attr("x", 0).attr("y", (d) => y(d.label) - constantBarHeight / 2).attr("width", (d) => Math.max(x(d.value), 1)).attr("height", constantBarHeight).attr("rx", cornerRadius).attr("ry", cornerRadius).style("fill", barColor).style("cursor", "pointer").on("mouseover", function(event, d) {
          let [xPos, yPos] = d3.pointer(event);
          tooltip.style("visibility", "visible").style("opacity", "1").style("transform", "translateY(10px)").style("pointer-events", "none").html(() => {
            let html = `${d.label}<br />`;
            for (let [key2, value2] of d.tooltipData.entries()) {
              html += `<strong>${key2}:</strong> ${value2}<br/>`;
            }
            return html;
          }).style("top", yPos + 10 + "px").style("left", xPos + 10 + "px");
          d3.select(this).style("fill", lightenColor);
        }).on("mousemove", function(event) {
          let [xPos, yPos] = d3.pointer(event);
          tooltip.style("top", yPos + 10 + "px").style("left", xPos + 10 + "px");
        }).on("mouseout", function(event, d) {
          tooltip.style("visibility", "hidden").style("opacity", "0").style("transform", "translateY(0px)");
          d3.select(this).style("fill", barColor);
        });
        svg.append("g").attr("class", "axis-label").attr("transform", `translate(0,${Math.max(height, totalBarsHeight)})`).style("font-family", "Inter, sans-serif").style("font-weight", "400").call(d3.axisBottom(x).tickFormat((d) => {
          const maxValueLength = 15;
          return d.toString().length > maxValueLength ? d.toString().slice(0, maxValueLength) + "..." : d;
        })).select(".domain").remove();
        svg.append("g").style("font-family", "Inter, sans-serif").call(d3.axisLeft(y).tickFormat((d) => {
          const maxLabelLength = 15;
          return d.length > maxLabelLength ? d.slice(0, maxLabelLength) + "..." : d;
        }).tickSize(0)).select(".domain").remove();
      };
      function get_transformed_data_for_progress_bar(data2) {
        let transformedData = [];
        for (let idx = 0; idx < data2.labels.length; idx++) {
          let label = data2.labels[idx];
          transformedData.push({
            label,
            occupied: data2.datasets[0].values[idx],
            remaining: 100 - data2.datasets[0].values[idx]
          });
        }
        transformedData.sort((a, b) => a.label > b.label ? 1 : b.label > a.label ? -1 : 0);
        return transformedData;
      }
      frappe.widget.widget_factory.chart.prototype.render_progress_bar = async function render_progress_bar() {
        await load_d3();
        const chartSettings = this.get_chart_args();
        const progressCompletedColor = chartSettings.colors[0] || "#00b87c";
        const progressToBeCompletedColor = chartSettings.colors[1] || "#333";
        const transformedData = get_transformed_data_for_progress_bar(this.data);
        this.chart_wrapper.empty();
        const $chart = this.chart_wrapper[0];
        $(this.chart_wrapper).css("position", "relative");
        const chartDimensions = $chart.getBoundingClientRect();
        const containerHeight = this.widget[0].getBoundingClientRect().height;
        const margin = {
          top: containerHeight * 0.1,
          right: chartDimensions.width * 0.15,
          bottom: containerHeight * 0.1,
          left: chartDimensions.width * 0.15
        };
        let relativeHeight = containerHeight;
        let relativeWidth = chartDimensions.width;
        const width = relativeWidth - margin.left - margin.right;
        const height = relativeHeight - margin.top - margin.bottom;
        const data2 = transformedData;
        const totalRecords = data2.length;
        const maxBarHeightPercent = 0.05;
        const minBarHeightPercent = 0.03;
        const barHeight = Math.max(
          containerHeight * minBarHeightPercent,
          Math.min(containerHeight * maxBarHeightPercent, height / (totalRecords * 4))
        );
        const labelSize = Math.max(12, Math.min(16, containerHeight * 0.03));
        const labelHeight = barHeight;
        const labelBarGap = barHeight * 0.8;
        const singleBarComponentHeight = labelHeight + labelBarGap + barHeight;
        const barSpacing = singleBarComponentHeight * 0.9;
        const svg = d3.select($chart).append("svg").attr("width", relativeWidth).attr("height", relativeHeight).append("g").attr("transform", `translate(${margin.left}, ${margin.top})`);
        const tooltip = d3.select($chart).append("div").style("position", "absolute").style("visibility", "hidden").style("background-color", "white").style("color", "black").style("border", "1px solid grey").style("border-radius", "8px").style("padding", "10px 15px").style("font-size", "14px").style("box-shadow", "0 4px 10px rgba(0, 0, 0, 0.2)").style("opacity", "0").style("transition", "opacity 0.3s ease, transform 0.2s ease").style("pointer-events", "none").style("z-index", "1000");
        const totalContentHeight = totalRecords * singleBarComponentHeight + (totalRecords - 1) * barSpacing;
        const verticalOffset = (height - totalContentHeight) / 4;
        const bars = svg.selectAll(".bar-container").data(data2).enter().append("g").attr("class", "bar-container").attr("transform", (d, i2) => {
          const yPos = i2 * (singleBarComponentHeight + barSpacing) + verticalOffset;
          return `translate(0, ${yPos})`;
        });
        bars.append("text").attr("x", 0).attr("y", labelHeight * 0.8).text((d) => d.label).style("font-family", "Inter, sans-serif").style("font-size", `${labelSize}px`).style("font-weight", "500").style("fill", progressToBeCompletedColor);
        bars.append("text").attr("x", width).attr("y", labelHeight * 0.8).attr("text-anchor", "end").text((d) => `${d.occupied} %`).style("font-family", "Inter, sans-serif").style("font-size", `${labelSize}px`).style("font-weight", "500").style("fill", "#333");
        bars.append("rect").attr("class", "background-bar").attr("x", 0).attr("y", labelHeight + labelBarGap).attr("width", width).attr("height", barHeight).attr("rx", Math.max(3, barHeight * 0.25)).attr("ry", Math.max(3, barHeight * 0.25)).style("fill", "#f5f5f5");
        bars.append("rect").attr("class", "progress-bar").attr("x", 0).attr("y", labelHeight + labelBarGap).attr("width", (d) => d.occupied / (d.occupied + d.remaining) * width).attr("height", barHeight).attr("rx", Math.max(3, barHeight * 0.25)).attr("ry", Math.max(3, barHeight * 0.25)).style("fill", progressCompletedColor).on("mouseover", function(event, d) {
          let [xPos, yPos] = d3.pointer(event);
          tooltip.style("visibility", "visible").style("opacity", "1").style("transform", "translateY(10px)").style("pointer-events", "none").style("font-family", "Inter, sans-serif").html(`
                    <div style="font-weight: bold; margin-bottom: 5px;">${d.label}</div>
                    <div>Occupied: ${d.occupied}%</div>
                    <div>Available: ${d.remaining}%</div>
                    <div>Total: ${d.occupied + d.remaining}%</div>
                `).style("top", yPos + 10 + "px").style("left", xPos + 10 + "px");
        }).on("mousemove", function(event) {
          let [xPos, yPos] = d3.pointer(event);
          tooltip.style("top", yPos + 10 + "px").style("left", xPos + 10 + "px");
        }).on("mouseout", function() {
          tooltip.style("visibility", "hidden").style("opacity", "0").style("transform", "translateY(0px)");
        });
        bars.selectAll(".background-bar").on("mouseover", function(event, d) {
          let [xPos, yPos] = d3.pointer(event);
          tooltip.style("visibility", "visible").style("opacity", "1").style("transform", "translateY(10px)").style("pointer-events", "none").style("font-family", "Inter, sans-serif").html(`
                    <div style="font-weight: bold; margin-bottom: 5px;">${d.label}</div>
                    <div>Occupied: ${d.occupied}%</div>
                    <div>Available: ${d.remaining}%</div>
                    <div>Total: ${d.occupied + d.remaining}%</div>
                `).style("top", yPos + 10 + "px").style("left", xPos + 10 + "px");
        }).on("mousemove", function(event) {
          let [xPos, yPos] = d3.pointer(event);
          tooltip.style("top", yPos + 10 + "px").style("left", xPos + 10 + "px");
        }).on("mouseout", function() {
          tooltip.style("visibility", "hidden").style("opacity", "0").style("transform", "translateY(0px)");
        });
      };
    }
  });

  // ../peoplenext/peoplenext/public/js/peoplenext.bundle.js
  var import_chart_widget = __toESM(require_chart_widget());

  // ../peoplenext/peoplenext/public/js/frappe/widgets/number_card_widget.js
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
  };
  frappe.widget.widget_factory.number_card.prototype.get_settings = function get_settings(type) {
    this.filters = this.get_filters();
    if (!$.isEmptyObject(this.dashboard_filters)) {
      for (const [key2, value2] of Object.entries(this.dashboard_filters)) {
        this.filters[key2] = value2;
      }
    }
    const settings_map = {
      Custom: {
        method: this.card_doc.method,
        args: {
          filters: this.filters
        },
        get_number: (res2) => this.get_number_for_custom_card(res2)
      },
      Report: {
        method: "frappe.desk.query_report.run",
        args: {
          report_name: this.card_doc.report_name,
          filters: this.filters,
          ignore_prepared_report: 1
        },
        get_number: (res2) => this.get_number_for_report_card(res2)
      },
      "Document Type": {
        method: "frappe.desk.doctype.number_card.number_card.get_result",
        args: {
          doc: this.card_doc,
          filters: this.filters
        },
        get_number: (res2) => this.get_number_for_doctype_card(res2)
      }
    };
    return settings_map[type];
  };
  frappe.widget.widget_factory.number_card.prototype.apply_card_styles = function apply_card_styles() {
    const card_color = this.card_doc.color;
    const card_background_color = this.card_doc.custom_background_color;
    const card_title = this.card_doc.name;
    if (card_background_color) {
      this.widget.attr("style", `background-color : ${card_background_color}`);
    }
    if (card_color) {
      this.head.attr("style", `color : ${card_color}`);
      $(`span[title='${card_title}']`).attr("style", `color : ${card_color}`);
    }
  };
  frappe.widget.widget_factory.number_card.prototype.make_card = function make_card() {
    const cardName = this.number_card_name || this.name;
    const card = frappe.boot.number_card_map[cardName];
    if (!card) {
      if (this.document_type) {
        frappe.run_serially([
          () => this.create_number_card(),
          () => this.render_card()
        ]);
      } else {
        this.delete(false);
        return;
      }
    } else {
      this.card_doc = card;
      this.render_card();
    }
    this.set_events();
  };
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
  };
  frappe.widget.widget_factory.number_card.prototype.get_label_image = function get_label_image() {
    if (!this.card_doc.show_svg_image)
      return null;
    const svgImage = `${this.card_doc.label_svg_code}`;
    return svgImage;
  };
  frappe.widget.widget_factory.number_card.prototype.get_percentage_stats = async function get_percentage_stats() {
    if (this.card_doc.type === "Report" && this.card_doc.percentage_stat_field) {
      const result2 = await this.get_percentage_stats_for_type_report();
      this.percentage_stat = frappe.utils.shorten_number(result2);
      return;
    }
    return frappe.xcall("frappe.desk.doctype.number_card.number_card.get_percentage_difference", {
      doc: this.card_doc,
      filters: this.filters,
      result: this.number
    }).then((res2) => {
      if (res2 !== void 0) {
        this.percentage_stat = frappe.utils.shorten_number(res2);
      }
    });
  };
  frappe.widget.widget_factory.number_card.prototype.get_percentage_stats_for_type_report = function get_percentage_stats_for_type_report() {
    if (this.card_doc.type !== "Report")
      return;
    const percentage_stat_field = this.card_doc.percentage_stat_field;
    const percentage_stats = this.data.result[0][percentage_stat_field];
    if (percentage_stats === void 0) {
      frappe.throw("No valid <strong>percentage_stat_field</strong> found!");
    }
    return percentage_stats;
  };
  frappe.widget.widget_factory.number_card.prototype.render_stats = function render_stats() {
    if (["Document Type", "Report"].includes(this.card_doc.type)) {
      res = Boolean(this.card_doc.percentage_stat_field) && Boolean(this.card_doc.percentage_stat_text);
      if (this.card_doc.show_percentage_stats || res) {
        let caret_html = "";
        let color_class = "";
        return this.get_percentage_stats().then(() => {
          if (this.percentage_stat == 0 || this.percentage_stat == void 0) {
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
            Yearly: __("since last year")
          };
          let stats_qualifier;
          if (this.card_doc.type === "Report" && !$.isEmptyObject(this.card_doc.percentage_stat_text)) {
            stats_qualifier = this.card_doc.percentage_stat_text;
          } else {
            stats_qualifier = stats_qualifier_map[this.card_doc.stats_time_interval];
          }
          let stat = (() => {
            if (this.percentage_stat == void 0)
              return NaN;
            const parts = this.percentage_stat.split(" ");
            const symbol = parts[1] || "";
            return Math.abs(parts[0]) + " " + symbol;
          })();
          if (isNaN(stat))
            return;
          $(this.body).find(".widget-content").append(`<div class="card-stats ${color_class}">
					<span class="percentage-stat-area">
						${caret_html} ${stat} % ${stats_qualifier}
					</span>
				</div>`);
        });
      }
    }
  };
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
  };

  // ../peoplenext/peoplenext/public/js/frappe/widgets/widget_group.js
  frappe.widget.WidgetGroup.prototype.add_widget = function add_widget(widget) {
    let widget_object = frappe.widget.make_widget(__spreadProps(__spreadValues({}, widget), {
      widget_type: this.type,
      container: this.body,
      height: this.height || null,
      dashboard_filters: this.dashboard_filters,
      options: __spreadProps(__spreadValues({}, this.options), {
        on_delete: (name) => this.on_delete(name)
      })
    }));
    this.widgets_list.push(widget_object);
    this.widgets_dict[widget.name] = widget_object;
    return widget_object;
  };
})();
//# sourceMappingURL=peoplenext.bundle.Q7CDJSAY.js.map

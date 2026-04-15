# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class WorkOrderCostEntry(Document):
	def validate(self):
		self._validate_work_order_context()
		self._set_total_cost()

	def on_submit(self):
		self._sync_work_order_actual_costs()

	def on_cancel(self):
		self._sync_work_order_actual_costs()

	def _validate_work_order_context(self):
		wo = frappe.db.get_value(
			"Work Order",
			self.work_order,
			["company", "branch", "docstatus", "status"],
			as_dict=True,
		)
		if not wo:
			frappe.throw(_("Work Order does not exist."), title=_("Work Order"))
		if wo.company != self.company or wo.branch != self.branch:
			frappe.throw(_("Work Order must belong to the same company and branch."), title=_("Work Order"))
		if wo.docstatus == 2 or wo.status == "Cancelled":
			frappe.throw(_("Cannot post cost entry against a cancelled Work Order."), title=_("Work Order"))

	def _set_total_cost(self):
		self.total_cost = flt(flt(self.material_cost) + flt(self.operation_cost) + flt(self.overhead_cost), 2)
		if self.total_cost <= 0:
			frappe.throw(_("Total Cost must be greater than zero."), title=_("Cost Entry"))

	def _sync_work_order_actual_costs(self):
		wo = frappe.get_doc("Work Order", self.work_order)
		wo.refresh_actual_costs_from_entries()
		wo.db_set("actual_material_cost", wo.actual_material_cost, update_modified=False)
		wo.db_set("actual_operation_cost", wo.actual_operation_cost, update_modified=False)
		wo.db_set("actual_overhead_cost", wo.actual_overhead_cost, update_modified=False)
		wo.db_set("actual_total_cost", wo.actual_total_cost, update_modified=False)
		wo.db_set("cost_variance", wo.cost_variance, update_modified=False)


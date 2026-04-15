# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ProductionLog(Document):
	def validate(self):
		self._validate_work_order_context()
		if flt(self.run_time_mins) < 0 or flt(self.downtime_mins) < 0:
			frappe.throw(_("Run/Downtime cannot be negative."), title=_("Production Log"))
		if flt(self.output_qty) < 0 or flt(self.scrap_qty) < 0:
			frappe.throw(_("Output/Scrap cannot be negative."), title=_("Production Log"))

	def on_submit(self):
		wo = frappe.get_doc("Work Order", self.work_order)
		if wo.status in ("Draft", "Released"):
			wo.db_set("status", "In Progress", update_modified=False)
		if flt(self.operation_cost):
			wo.apply_actual_cost_delta(operation=flt(self.operation_cost))

	def on_cancel(self):
		wo = frappe.get_doc("Work Order", self.work_order)
		if flt(self.operation_cost):
			wo.apply_actual_cost_delta(operation=-flt(self.operation_cost))

	def _validate_work_order_context(self):
		wo = frappe.db.get_value("Work Order", self.work_order, ["company", "branch", "status"], as_dict=True)
		if not wo:
			frappe.throw(_("Work Order does not exist."), title=_("Work Order"))
		if wo.company != self.company or wo.branch != self.branch:
			frappe.throw(_("Work Order must belong to the same company and branch."), title=_("Work Order"))
		if wo.status == "Cancelled":
			frappe.throw(_("Cannot log production against cancelled Work Order."), title=_("Work Order"))


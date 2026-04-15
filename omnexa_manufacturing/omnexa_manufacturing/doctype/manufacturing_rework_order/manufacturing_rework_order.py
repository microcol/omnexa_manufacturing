# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ManufacturingReworkOrder(Document):
	def validate(self):
		self._validate_context()
		if flt(self.qty) <= 0:
			frappe.throw(_("Rework Qty must be greater than zero."), title=_("Rework"))
		if flt(self.rework_cost) < 0:
			frappe.throw(_("Rework Cost cannot be negative."), title=_("Rework"))

	def on_submit(self):
		wo = frappe.get_doc("Work Order", self.work_order)
		if flt(self.rework_cost):
			wo.apply_actual_cost_delta(operation=flt(self.rework_cost))
		qc = frappe.get_doc("Manufacturing Quality Check", self.quality_check)
		if not qc.rework_order:
			qc.db_set("rework_order", self.name, update_modified=False)

	def on_cancel(self):
		wo = frappe.get_doc("Work Order", self.work_order)
		if flt(self.rework_cost):
			wo.apply_actual_cost_delta(operation=-flt(self.rework_cost))
		qc = frappe.get_doc("Manufacturing Quality Check", self.quality_check)
		if qc.rework_order == self.name:
			qc.db_set("rework_order", None, update_modified=False)

	def _validate_context(self):
		qc = frappe.db.get_value(
			"Manufacturing Quality Check",
			self.quality_check,
			["company", "branch", "work_order", "rework_required"],
			as_dict=True,
		)
		if not qc:
			frappe.throw(_("Quality Check does not exist."), title=_("Rework"))
		if qc.company != self.company or qc.branch != self.branch or qc.work_order != self.work_order:
			frappe.throw(_("Rework must match Quality Check company/branch/work order."), title=_("Rework"))
		if not qc.rework_required:
			frappe.throw(_("Selected Quality Check does not require rework."), title=_("Rework"))


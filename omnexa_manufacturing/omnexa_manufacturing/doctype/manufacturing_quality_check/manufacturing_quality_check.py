# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ManufacturingQualityCheck(Document):
	def validate(self):
		self._validate_work_order_context()
		if self.result == "Pass":
			self.rework_required = 0
			self.defect_qty = 0
		if self.result in ("Fail", "Rework") and flt(self.defect_qty) <= 0:
			frappe.throw(_("Defect Qty must be greater than zero for Fail/Rework."), title=_("Quality Check"))
		if self.result == "Rework":
			self.rework_required = 1

	def _validate_work_order_context(self):
		wo = frappe.db.get_value("Work Order", self.work_order, ["company", "branch", "status"], as_dict=True)
		if not wo:
			frappe.throw(_("Work Order does not exist."), title=_("Work Order"))
		if wo.company != self.company or wo.branch != self.branch:
			frappe.throw(_("Work Order must belong to same company and branch."), title=_("Work Order"))
		if wo.status == "Cancelled":
			frappe.throw(_("Cannot inspect cancelled Work Order."), title=_("Work Order"))


# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from omnexa_manufacturing.utils.gl import post_gl_journal


class WorkOrderScrapEntry(Document):
	def validate(self):
		self._validate_work_order_context()
		if flt(self.qty) <= 0:
			frappe.throw(_("Qty must be greater than zero."), title=_("Scrap"))
		if flt(self.scrap_value) <= 0:
			frappe.throw(_("Scrap Value must be greater than zero."), title=_("Scrap"))
		if self.accounting_treatment == "Record as Income" and not self.scrap_income_account:
			frappe.throw(_("Scrap Income Account is required for income treatment."), title=_("Accounts"))
		if self.accounting_treatment == "Allocate to Cost Center" and not self.variance_account:
			frappe.throw(_("Variance Account is required for variance allocation."), title=_("Accounts"))

	def on_submit(self):
		self._post_gl_and_update_work_order(sign=1)

	def on_cancel(self):
		if self.journal_entry:
			je = frappe.get_doc("Journal Entry", self.journal_entry)
			if je.docstatus == 1:
				je.cancel()
		if self.accounting_treatment == "Deduct from Product Cost":
			self._update_work_order_cost(material_delta=flt(self.scrap_value))
		self.db_set("journal_entry", None, update_modified=False)

	def _validate_work_order_context(self):
		wo = frappe.db.get_value("Work Order", self.work_order, ["company", "branch", "status"], as_dict=True)
		if not wo:
			frappe.throw(_("Work Order does not exist."), title=_("Work Order"))
		if wo.company != self.company or wo.branch != self.branch:
			frappe.throw(_("Work Order must belong to the same company and branch."), title=_("Work Order"))
		if wo.status == "Cancelled":
			frappe.throw(_("Cannot post against a cancelled Work Order."), title=_("Work Order"))

	def _post_gl_and_update_work_order(self, sign=1):
		amount = flt(self.scrap_value)
		if self.accounting_treatment == "Deduct from Product Cost":
			lines = [
				{"account": self.scrap_inventory_account, "debit": amount, "credit": 0},
				{"account": self.wip_account, "debit": 0, "credit": amount},
			]
		elif self.accounting_treatment == "Record as Income":
			lines = [
				{"account": self.scrap_inventory_account, "debit": amount, "credit": 0},
				{"account": self.scrap_income_account, "debit": 0, "credit": amount},
			]
		else:
			lines = [
				{"account": self.scrap_inventory_account, "debit": amount, "credit": 0},
				{"account": self.variance_account, "debit": 0, "credit": amount},
			]

		je_name = post_gl_journal(
			company=self.company,
			branch=self.branch,
			posting_date=self.posting_date,
			reference=self.name,
			remarks=f"Scrap {self.scrap_type} for Work Order {self.work_order}",
			lines=lines,
		)
		self.db_set("journal_entry", je_name, update_modified=False)

		if self.accounting_treatment == "Deduct from Product Cost":
			self._update_work_order_cost(material_delta=-amount * sign)

	def _update_work_order_cost(self, material_delta):
		wo = frappe.get_doc("Work Order", self.work_order)
		wo.apply_actual_cost_delta(material=material_delta, operation=0, overhead=0)


# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate

from omnexa_manufacturing.utils.gl import post_gl_journal


class WorkOrder(Document):
	def validate(self):
		self._validate_branch_company_match()
		self._validate_dates()
		self._validate_bom_and_item()
		self._set_estimated_costs()
		self._set_variance()

	def on_submit(self):
		if self.status == "Draft":
			self.db_set("status", "Released", update_modified=False)

	def on_cancel(self):
		if self.variance_journal_entry:
			je = frappe.get_doc("Journal Entry", self.variance_journal_entry)
			if je.docstatus == 1:
				je.cancel()
			self.db_set("variance_journal_entry", None, update_modified=False)
		self.db_set("status", "Cancelled", update_modified=False)

	def on_update_after_submit(self):
		if self.status == "Completed" and not self.variance_journal_entry:
			self._post_auto_variance_journal()

	def _validate_branch_company_match(self):
		branch_company = frappe.db.get_value("Branch", self.branch, "company")
		if not branch_company:
			frappe.throw(_("Branch does not exist."), title=_("Branch"))
		if branch_company != self.company:
			frappe.throw(_("Branch belongs to another company."), title=_("Branch"))

	def _validate_dates(self):
		if getdate(self.planned_end_date) < getdate(self.planned_start_date):
			frappe.throw(_("Planned End Date cannot be before Planned Start Date."), title=_("Dates"))

	def _validate_bom_and_item(self):
		bom = frappe.db.get_value(
			"Manufacturing BOM",
			self.bom,
			["item", "company", "branch", "routing", "total_estimated_cost", "overhead_cost"],
			as_dict=True,
		)
		if not bom:
			frappe.throw(_("BOM does not exist."), title=_("BOM"))
		if bom.company != self.company or bom.branch != self.branch:
			frappe.throw(_("BOM must belong to the same company and branch."), title=_("BOM"))
		if bom.item != self.item:
			frappe.throw(_("Work Order item must match BOM item."), title=_("BOM"))
		if bom.routing and not self.routing:
			self.routing = bom.routing

	def _set_estimated_costs(self):
		bom = frappe.get_cached_doc("Manufacturing BOM", self.bom)
		qty_factor = flt(self.qty_to_produce) / (flt(bom.output_qty) or 1.0)
		self.estimated_material_cost = flt(bom.material_cost) * qty_factor

		operation_cost = 0.0
		if self.routing:
			routing = frappe.get_cached_doc("Manufacturing Routing", self.routing)
			operation_cost = flt(routing.total_routing_cost) * qty_factor
		self.estimated_operation_cost = flt(operation_cost, 2)

		if not flt(self.estimated_overhead_cost):
			self.estimated_overhead_cost = flt(bom.overhead_cost) * qty_factor

		self.estimated_total_cost = flt(
			flt(self.estimated_material_cost)
			+ flt(self.estimated_operation_cost)
			+ flt(self.estimated_overhead_cost),
			2,
		)

	def refresh_actual_costs_from_entries(self):
		rows = frappe.get_all(
			"Work Order Cost Entry",
			filters={"docstatus": 1, "work_order": self.name},
			fields=["material_cost", "operation_cost", "overhead_cost"],
		)
		self.actual_material_cost = flt(sum(flt(r.material_cost) for r in rows), 2)
		self.actual_operation_cost = flt(sum(flt(r.operation_cost) for r in rows), 2)
		self.actual_overhead_cost = flt(sum(flt(r.overhead_cost) for r in rows), 2)
		self.actual_total_cost = flt(
			flt(self.actual_material_cost) + flt(self.actual_operation_cost) + flt(self.actual_overhead_cost), 2
		)
		self._set_variance()

	def _set_variance(self):
		self.cost_variance = flt(flt(self.actual_total_cost) - flt(self.estimated_total_cost), 2)

	def _post_auto_variance_journal(self):
		if not (self.wip_account and self.finished_goods_account and self.variance_account):
			frappe.throw(
				_("Set WIP Account, Finished Goods Account and Variance Account before completing Work Order."),
				title=_("Variance JE"),
			)
		estimated = flt(self.estimated_total_cost)
		actual = flt(self.actual_total_cost) if flt(self.actual_total_cost) else estimated
		variance = flt(actual - estimated, 2)

		lines = [{"account": self.finished_goods_account, "debit": estimated, "credit": 0}]
		if variance > 0:
			lines.append({"account": self.variance_account, "debit": variance, "credit": 0})
		elif variance < 0:
			lines.append({"account": self.variance_account, "debit": 0, "credit": abs(variance)})
		lines.append({"account": self.wip_account, "debit": 0, "credit": actual})

		je_name = post_gl_journal(
			company=self.company,
			branch=self.branch,
			posting_date=self.planned_end_date,
			reference=self.name,
			remarks=f"Auto variance JE for Work Order {self.name}",
			lines=lines,
		)
		self.db_set("variance_journal_entry", je_name, update_modified=False)

	def apply_actual_cost_delta(self, *, material=0.0, operation=0.0, overhead=0.0):
		self.actual_material_cost = flt(flt(self.actual_material_cost) + flt(material), 2)
		self.actual_operation_cost = flt(flt(self.actual_operation_cost) + flt(operation), 2)
		self.actual_overhead_cost = flt(flt(self.actual_overhead_cost) + flt(overhead), 2)
		self.actual_total_cost = flt(
			flt(self.actual_material_cost) + flt(self.actual_operation_cost) + flt(self.actual_overhead_cost), 2
		)
		self._set_variance()
		self.db_set("actual_material_cost", self.actual_material_cost, update_modified=False)
		self.db_set("actual_operation_cost", self.actual_operation_cost, update_modified=False)
		self.db_set("actual_overhead_cost", self.actual_overhead_cost, update_modified=False)
		self.db_set("actual_total_cost", self.actual_total_cost, update_modified=False)
		self.db_set("cost_variance", self.cost_variance, update_modified=False)


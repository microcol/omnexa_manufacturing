# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ManufacturingRouting(Document):
	def validate(self):
		self._validate_branch_company_match()
		self._validate_operations()
		self._set_totals()
		self._validate_unique_code()

	def _validate_branch_company_match(self):
		branch_company = frappe.db.get_value("Branch", self.branch, "company")
		if not branch_company:
			frappe.throw(_("Branch does not exist."), title=_("Branch"))
		if branch_company != self.company:
			frappe.throw(_("Branch belongs to another company."), title=_("Branch"))

	def _validate_operations(self):
		if not self.operations:
			frappe.throw(_("At least one operation is required."), title=_("Routing"))
		seen = set()
		for row in self.operations:
			if flt(row.setup_time_mins) < 0 or flt(row.run_time_mins) < 0:
				frappe.throw(_("Row {0}: Time cannot be negative.").format(row.idx), title=_("Routing"))
			key = (row.sequence_id, row.operation_name)
			if key in seen:
				frappe.throw(_("Row {0}: Duplicate operation sequence/name pair.").format(row.idx), title=_("Routing"))
			seen.add(key)

	def _set_totals(self):
		labor = 0.0
		machine = 0.0
		for row in self.operations:
			hours = (flt(row.setup_time_mins) + flt(row.run_time_mins)) / 60.0
			labor += hours * flt(row.labor_cost_per_hour)
			machine += hours * flt(row.machine_cost_per_hour)
		self.total_labor_cost = flt(labor, 2)
		self.total_machine_cost = flt(machine, 2)
		self.total_routing_cost = flt(self.total_labor_cost + self.total_machine_cost, 2)

	def _validate_unique_code(self):
		existing = frappe.db.get_value(
			"Manufacturing Routing",
			{"company": self.company, "routing_code": self.routing_code},
			"name",
		)
		if existing and existing != self.name:
			frappe.throw(_("Routing Code must be unique per company."), title=_("Duplicate"))


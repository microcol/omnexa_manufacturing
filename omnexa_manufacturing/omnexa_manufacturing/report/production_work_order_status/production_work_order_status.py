# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from omnexa_core.omnexa_core.branch_access import get_allowed_branches


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("company"):
		frappe.throw(_("Company filter is required."), title=_("Filters"))

	conditions = ["wo.company = %(company)s", "wo.docstatus < 2"]
	if filters.get("branch"):
		conditions.append("wo.branch = %(branch)s")
	if filters.get("status"):
		conditions.append("wo.status = %(status)s")
	if filters.get("from_date"):
		conditions.append("wo.planned_start_date >= %(from_date)s")
	if filters.get("to_date"):
		conditions.append("wo.planned_end_date <= %(to_date)s")

	allowed = get_allowed_branches(company=filters.company)
	if allowed is not None:
		if not allowed:
			return _columns(), []
		filters.allowed_branches = tuple(allowed)
		conditions.append("wo.branch in %(allowed_branches)s")

	data = frappe.db.sql(
		f"""
		SELECT
			wo.name AS work_order,
			wo.item,
			wo.branch,
			wo.status,
			wo.manufacturing_mode,
			wo.ownership_mode,
			wo.qty_to_produce,
			wo.planned_start_date,
			wo.planned_end_date,
			wo.estimated_total_cost,
			wo.actual_total_cost,
			wo.cost_variance
		FROM `tabWork Order` wo
		WHERE {' AND '.join(conditions)}
		ORDER BY wo.planned_start_date DESC, wo.name DESC
		""",
		filters,
		as_dict=True,
	)

	return _columns(), data


def _columns():
	return [
		{"label": _("Work Order"), "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 150},
		{"label": _("Item"), "fieldname": "item", "fieldtype": "Link", "options": "Item", "width": 140},
		{"label": _("Branch"), "fieldname": "branch", "fieldtype": "Link", "options": "Branch", "width": 120},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 110},
		{"label": _("Mode"), "fieldname": "manufacturing_mode", "fieldtype": "Data", "width": 170},
		{"label": _("Ownership"), "fieldname": "ownership_mode", "fieldtype": "Data", "width": 130},
		{"label": _("Qty"), "fieldname": "qty_to_produce", "fieldtype": "Float", "width": 80},
		{"label": _("Planned Start"), "fieldname": "planned_start_date", "fieldtype": "Date", "width": 100},
		{"label": _("Planned End"), "fieldname": "planned_end_date", "fieldtype": "Date", "width": 100},
		{"label": _("Estimated Cost"), "fieldname": "estimated_total_cost", "fieldtype": "Currency", "width": 120},
		{"label": _("Actual Cost"), "fieldname": "actual_total_cost", "fieldtype": "Currency", "width": 120},
		{"label": _("Variance"), "fieldname": "cost_variance", "fieldtype": "Currency", "width": 120},
	]


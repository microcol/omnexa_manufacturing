# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.utils import flt
from omnexa_core.omnexa_core.branch_access import get_allowed_branches


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("company"):
		frappe.throw(_("Company filter is required."), title=_("Filters"))

	conditions = ["wo.company = %(company)s", "wo.docstatus < 2"]
	if filters.get("branch"):
		conditions.append("wo.branch = %(branch)s")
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

	rows = frappe.db.sql(
		f"""
		SELECT
			wo.name AS work_order,
			wo.item,
			wo.branch,
			wo.estimated_total_cost,
			wo.actual_total_cost,
			wo.cost_variance,
			COUNT(wce.name) AS cost_entries
		FROM `tabWork Order` wo
		LEFT JOIN `tabWork Order Cost Entry` wce
			ON wce.work_order = wo.name AND wce.docstatus = 1
		WHERE {' AND '.join(conditions)}
		GROUP BY wo.name, wo.item, wo.branch, wo.estimated_total_cost, wo.actual_total_cost, wo.cost_variance
		ORDER BY ABS(wo.cost_variance) DESC, wo.name DESC
		""",
		filters,
		as_dict=True,
	)

	data = []
	for r in rows:
		estimated = flt(r.estimated_total_cost)
		actual = flt(r.actual_total_cost)
		variance = flt(r.cost_variance)
		variance_pct = (variance / estimated * 100.0) if estimated else 0.0
		data.append(
			{
				"work_order": r.work_order,
				"item": r.item,
				"branch": r.branch,
				"cost_entries": r.cost_entries,
				"estimated_total_cost": estimated,
				"actual_total_cost": actual,
				"cost_variance": variance,
				"variance_percent": variance_pct,
			}
		)

	return _columns(), data


def _columns():
	return [
		{"label": _("Work Order"), "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 150},
		{"label": _("Item"), "fieldname": "item", "fieldtype": "Link", "options": "Item", "width": 150},
		{"label": _("Branch"), "fieldname": "branch", "fieldtype": "Link", "options": "Branch", "width": 120},
		{"label": _("Cost Entries"), "fieldname": "cost_entries", "fieldtype": "Int", "width": 100},
		{"label": _("Estimated"), "fieldname": "estimated_total_cost", "fieldtype": "Currency", "width": 120},
		{"label": _("Actual"), "fieldname": "actual_total_cost", "fieldtype": "Currency", "width": 120},
		{"label": _("Variance"), "fieldname": "cost_variance", "fieldtype": "Currency", "width": 120},
		{"label": _("Variance %"), "fieldname": "variance_percent", "fieldtype": "Percent", "width": 110},
	]


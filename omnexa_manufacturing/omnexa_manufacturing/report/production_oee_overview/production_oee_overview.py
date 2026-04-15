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

	conditions = ["wo.company = %(company)s", "wo.docstatus = 1"]
	if filters.get("branch"):
		conditions.append("wo.branch = %(branch)s")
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
			wo.branch,
			wo.qty_to_produce,
			COALESCE(SUM(pl.run_time_mins), 0) AS run_mins,
			COALESCE(SUM(pl.downtime_mins), 0) AS down_mins,
			COALESCE(SUM(pl.output_qty), 0) AS output_qty,
			COALESCE(SUM(CASE WHEN qc.result = 'Pass' THEN 1 ELSE 0 END), 0) AS pass_checks,
			COALESCE(COUNT(qc.name), 0) AS total_checks
		FROM `tabWork Order` wo
		LEFT JOIN `tabProduction Log` pl
			ON pl.work_order = wo.name AND pl.docstatus = 1
		LEFT JOIN `tabManufacturing Quality Check` qc
			ON qc.work_order = wo.name AND qc.docstatus = 1
		WHERE {' AND '.join(conditions)}
		GROUP BY wo.name, wo.branch, wo.qty_to_produce
		ORDER BY wo.name DESC
		""",
		filters,
		as_dict=True,
	)

	data = []
	for r in rows:
		run_mins = flt(r.run_mins)
		down_mins = flt(r.down_mins)
		total_time = run_mins + down_mins
		availability = (run_mins / total_time * 100.0) if total_time else 0.0

		planned_output = flt(r.qty_to_produce) or 1.0
		performance = (flt(r.output_qty) / planned_output * 100.0) if planned_output else 0.0

		total_checks = flt(r.total_checks)
		quality = (flt(r.pass_checks) / total_checks * 100.0) if total_checks else 100.0

		oee = (availability * performance * quality) / 10000.0
		data.append(
			{
				"work_order": r.work_order,
				"branch": r.branch,
				"run_mins": run_mins,
				"downtime_mins": down_mins,
				"output_qty": flt(r.output_qty),
				"availability_percent": availability,
				"performance_percent": performance,
				"quality_percent": quality,
				"oee_percent": oee,
			}
		)

	return _columns(), data


def _columns():
	return [
		{"label": _("Work Order"), "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 150},
		{"label": _("Branch"), "fieldname": "branch", "fieldtype": "Link", "options": "Branch", "width": 120},
		{"label": _("Run Mins"), "fieldname": "run_mins", "fieldtype": "Float", "width": 100},
		{"label": _("Downtime Mins"), "fieldname": "downtime_mins", "fieldtype": "Float", "width": 120},
		{"label": _("Output Qty"), "fieldname": "output_qty", "fieldtype": "Float", "width": 100},
		{"label": _("Availability %"), "fieldname": "availability_percent", "fieldtype": "Percent", "width": 120},
		{"label": _("Performance %"), "fieldname": "performance_percent", "fieldtype": "Percent", "width": 120},
		{"label": _("Quality %"), "fieldname": "quality_percent", "fieldtype": "Percent", "width": 100},
		{"label": _("OEE %"), "fieldname": "oee_percent", "fieldtype": "Percent", "width": 90},
	]


# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

from __future__ import annotations

import frappe
from frappe.utils import cint, flt
from omnexa_core.omnexa_core.branch_access import get_allowed_branches


@frappe.whitelist()
def get_manufacturing_items(
	company: str,
	product_type: str | None = None,
	manufacturing_role: str | None = None,
	only_dynamic: int | str = 0,
):
	"""Filter items for dynamic manufacturing screens and BOM builders."""
	filters: dict = {"company": company, "disabled": 0}
	if product_type:
		filters["product_type"] = product_type
	if manufacturing_role:
		filters["manufacturing_role"] = manufacturing_role
	if cint(only_dynamic):
		filters["requires_dynamic_composition"] = 1

	return frappe.get_all(
		"Item",
		filters=filters,
		fields=[
			"name",
			"item_code",
			"item_name",
			"product_type",
			"manufacturing_role",
			"is_stock_item",
			"can_be_manufactured",
			"requires_dynamic_composition",
		],
		order_by="item_code asc",
	)


def _kpi_conditions(company: str | None = None, branch: str | None = None):
	conds = ["docstatus < 2"]
	values = {}
	if company:
		conds.append("company = %(company)s")
		values["company"] = company
	if branch:
		conds.append("branch = %(branch)s")
		values["branch"] = branch

	allowed = get_allowed_branches(company=company) if company else None
	if allowed is not None:
		if not allowed:
			conds.append("1=0")
		else:
			values["allowed_branches"] = tuple(allowed)
			conds.append("branch in %(allowed_branches)s")
	return conds, values


@frappe.whitelist()
def kpi_open_work_orders():
	company = frappe.defaults.get_user_default("Company")
	conds, values = _kpi_conditions(company=company)
	conds.append("status in ('Draft','Released','In Progress')")
	value = frappe.db.sql(
		f"SELECT COUNT(*) FROM `tabWork Order` WHERE {' AND '.join(conds)}",
		values,
	)[0][0]
	return {"value": cint(value), "fieldtype": "Int", "route": ["List", "Work Order"]}


@frappe.whitelist()
def kpi_delayed_work_orders():
	company = frappe.defaults.get_user_default("Company")
	conds, values = _kpi_conditions(company=company)
	conds.append("status = 'Delayed'")
	value = frappe.db.sql(
		f"SELECT COUNT(*) FROM `tabWork Order` WHERE {' AND '.join(conds)}",
		values,
	)[0][0]
	return {"value": cint(value), "fieldtype": "Int", "route": ["List", "Work Order"]}


@frappe.whitelist()
def kpi_total_variance():
	company = frappe.defaults.get_user_default("Company")
	conds, values = _kpi_conditions(company=company)
	value = frappe.db.sql(
		f"SELECT COALESCE(SUM(cost_variance), 0) FROM `tabWork Order` WHERE {' AND '.join(conds)}",
		values,
	)[0][0]
	return {"value": flt(value), "fieldtype": "Currency", "route": ["List", "Work Order"]}


@frappe.whitelist()
def kpi_avg_oee():
	company = frappe.defaults.get_user_default("Company")
	conds, values = _kpi_conditions(company=company)
	value = frappe.db.sql(
		f"""
		SELECT
			COALESCE(
				AVG(
					CASE
						WHEN (pl.run_mins + pl.down_mins) > 0 AND wo.qty_to_produce > 0 THEN
							(pl.run_mins / (pl.run_mins + pl.down_mins)) *
							(pl.output_qty / wo.qty_to_produce) *
							(qc.pass_ratio)
						ELSE 0
					END
				) * 100,
				0
			) AS avg_oee
		FROM `tabWork Order` wo
		LEFT JOIN (
			SELECT work_order, SUM(run_time_mins) AS run_mins, SUM(downtime_mins) AS down_mins, SUM(output_qty) AS output_qty
			FROM `tabProduction Log`
			WHERE docstatus = 1
			GROUP BY work_order
		) pl ON pl.work_order = wo.name
		LEFT JOIN (
			SELECT work_order,
				   CASE WHEN COUNT(*) > 0 THEN SUM(CASE WHEN result='Pass' THEN 1 ELSE 0 END) / COUNT(*) ELSE 1 END AS pass_ratio
			FROM `tabManufacturing Quality Check`
			WHERE docstatus = 1
			GROUP BY work_order
		) qc ON qc.work_order = wo.name
		WHERE {' AND '.join(conds)}
		""",
		values,
	)[0][0]
	return {"value": flt(value, 2), "fieldtype": "Percent", "route": ["query-report", "Production OEE Overview"]}


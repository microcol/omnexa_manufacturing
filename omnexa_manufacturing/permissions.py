# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe

from omnexa_core.omnexa_core.branch_access import enforce_branch_access, get_allowed_branches
from omnexa_core.omnexa_core.user_context import apply_company_branch_defaults


def enforce_branch_access_for_doc(doc, method=None):
	enforce_branch_access(doc)


def populate_company_branch_from_user_context(doc, method=None):
	apply_company_branch_defaults(doc)


def _get_query_for_table(table: str, user=None):
	user = user or frappe.session.user
	allowed = get_allowed_branches(user)
	if allowed is None:
		return ""
	if not allowed:
		return "1=0"
	quoted = ", ".join([frappe.db.escape(v) for v in allowed])
	return f"(`tab{table}`.branch in ({quoted}) or `tab{table}`.branch is null or `tab{table}`.branch = '')"


def manufacturing_bom_query_conditions(user=None):
	return _get_query_for_table("Manufacturing BOM", user)


def manufacturing_routing_query_conditions(user=None):
	return _get_query_for_table("Manufacturing Routing", user)


def work_center_query_conditions(user=None):
	return _get_query_for_table("Work Center", user)


def work_order_query_conditions(user=None):
	return _get_query_for_table("Work Order", user)


def manufacturing_product_profile_query_conditions(user=None):
	return _get_query_for_table("Manufacturing Product Profile", user)


def work_order_cost_entry_query_conditions(user=None):
	return _get_query_for_table("Work Order Cost Entry", user)


def work_order_material_entry_query_conditions(user=None):
	return _get_query_for_table("Work Order Material Entry", user)


def work_order_scrap_entry_query_conditions(user=None):
	return _get_query_for_table("Work Order Scrap Entry", user)


def production_log_query_conditions(user=None):
	return _get_query_for_table("Production Log", user)


def manufacturing_quality_check_query_conditions(user=None):
	return _get_query_for_table("Manufacturing Quality Check", user)


def manufacturing_rework_order_query_conditions(user=None):
	return _get_query_for_table("Manufacturing Rework Order", user)


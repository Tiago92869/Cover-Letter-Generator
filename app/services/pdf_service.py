"""PDF export service for rendered WebEngine cover letters."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Callable, Optional


class PDFService:
	"""Handles PDF filename creation and export from QWebEngineView."""

	@staticmethod
	def build_filename_with_name(user_name: Optional[str] = None) -> str:
		"""Build filename as <Name> Cover Letter.pdf (spaces and special chars sanitized)."""
		if user_name:
			safe_name = PDFService._sanitize_filename_component(user_name)
			if safe_name:
				return f"{safe_name} Cover Letter.pdf"
		return "Cover Letter.pdf"

	@staticmethod
	def build_default_filename(company_name: Optional[str] = None, date_str: Optional[str] = None) -> str:
		"""Build default filename using requested format.

		With company: CoverLetter_<CompanyName>_<YYYY-MM-DD>.pdf
		Without company: CoverLetter_<YYYY-MM-DD>.pdf
		"""
		current_date = PDFService._resolve_date(date_str)
		safe_company = PDFService._sanitize_filename_component(company_name or "")

		if safe_company:
			return f"CoverLetter_{safe_company}_{current_date}.pdf"
		return f"CoverLetter_{current_date}.pdf"

	@staticmethod
	def export_webview_to_pdf(web_view, output_path: str, on_finished: Callable[[bool, str, str], None]) -> None:
		"""Export QWebEngineView content to PDF.

		Args:
			web_view: QWebEngineView instance.
			output_path: Target file path.
			on_finished: Callback signature (success, message, output_path).
		"""
		try:
			page = web_view.page()
			if page is None:
				on_finished(False, "Preview page is not available.", output_path)
				return

			def handle_pdf_data(pdf_data):
				try:
					if not pdf_data or len(pdf_data) == 0:
						on_finished(False, "Failed to generate PDF content.", output_path)
						return

					Path(output_path).write_bytes(bytes(pdf_data))
					on_finished(True, "PDF exported successfully.", output_path)
				except Exception as exc:
					on_finished(False, f"Failed to save PDF file: {str(exc)}", output_path)

			# Generate PDF bytes from the rendered page (A4 is controlled by CSS/print layout).
			page.printToPdf(handle_pdf_data)
		except Exception as exc:
			on_finished(False, f"PDF export failed: {str(exc)}", output_path)

	@staticmethod
	def _sanitize_filename_component(value: str) -> str:
		"""Convert arbitrary company name to file-safe token."""
		value = value.strip()
		if not value:
			return ""
		value = re.sub(r"\s+", "_", value)
		value = re.sub(r"[^A-Za-z0-9_\-]", "", value)
		return value[:60]

	@staticmethod
	def _resolve_date(date_str: Optional[str]) -> str:
		"""Return YYYY-MM-DD date token, defaulting to today."""
		if date_str:
			match = re.search(r"\d{4}-\d{2}-\d{2}", date_str)
			if match:
				return match.group(0)
		return date.today().isoformat()

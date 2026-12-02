"""Save any HTML page as a PDF file (patient summaries, invoices)."""
from datetime import datetime
from html import escape

from PyQt6.QtGui import QPageLayout, QPageSize, QTextDocument
from PyQt6.QtCore import QMarginsF
from PyQt6.QtPrintSupport import QPrinter
from PyQt6.QtWidgets import QFileDialog

HOSPITAL_NAME = "Patient Record System - Hospital Edition"


def page_html(title, body_html, prepared_by):
    """Wrap the content in a standard letterhead and footer."""
    return f"""
    <html><body style="font-family: 'Segoe UI', Arial; font-size: 10pt; color: #1F2933;">
      <table width="100%" cellspacing="0" cellpadding="0"><tr>
        <td><span style="font-size: 16pt; font-weight: bold; color: #0F5C6E;">{escape(HOSPITAL_NAME)}</span><br>
            <span style="color: #5F6B76;">Freetown, Sierra Leone</span></td>
        <td align="right"><span style="font-size: 14pt; font-weight: bold;">{escape(title)}</span><br>
            <span style="color: #5F6B76;">{datetime.now():%d %B %Y, %H:%M}</span></td>
      </tr></table>
      <hr style="border: 0; border-top: 2px solid #0F5C6E;">
      {body_html}
      <p style="color: #5F6B76; font-size: 8pt; margin-top: 24px;">
        Prepared by {escape(prepared_by)}. Confidential medical information - handle with care.
      </p>
    </body></html>"""


def table_html(headings, rows):
    head = "".join(f'<th align="left" style="background:#EEF3F6; padding:6px;">{escape(str(h))}</th>'
                   for h in headings)
    body = "".join("<tr>" + "".join(f'<td style="padding:6px; border-bottom:1px solid #DCE3E8;">'
                                    f'{escape(str(value if value is not None else ""))}</td>' for value in row)
                   + "</tr>" for row in rows)
    return f'<table width="100%" cellspacing="0" cellpadding="0"><tr>{head}</tr>{body}</table>'


def save_html_as_pdf(parent, html, suggested_name):
    """Ask where to save, then write the PDF. Returns the file path, or None if cancelled."""
    file_path, _ = QFileDialog.getSaveFileName(parent, "Save as PDF", suggested_name, "PDF files (*.pdf)")
    if not file_path:
        return None
    if not file_path.lower().endswith(".pdf"):
        file_path += ".pdf"
    write_pdf(html, file_path)
    return file_path


def write_pdf(html, file_path):
    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
    printer.setOutputFileName(file_path)
    printer.setPageLayout(QPageLayout(QPageSize(QPageSize.PageSizeId.A4),
                                      QPageLayout.Orientation.Portrait, QMarginsF(15, 15, 15, 15),
                                      QPageLayout.Unit.Millimeter))
    document = QTextDocument()
    document.setHtml(html)
    document.print(printer)
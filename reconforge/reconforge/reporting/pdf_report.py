from weasyprint import HTML
import tempfile
import logging
from .html_report import generate_html_report

logger = logging.getLogger(__name__)

async def generate_pdf_report(scan_id, db):
    html_content = await generate_html_report(scan_id, db)
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        try:
            # For weasyprint >= 59, use presentational_hints if available
            HTML(string=html_content).write_pdf(tmp.name, presentational_hints=True)
        except TypeError:
            # Fallback for older versions or if argument is not accepted
            HTML(string=html_content).write_pdf(tmp.name)
        except Exception as e:
            logger.error(f"PDF generation failed: {e}")
            raise
        return tmp.name
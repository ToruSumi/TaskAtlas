"""Web routes for Annual Plan Viewer.

Handles HTML rendering and view endpoints.
"""

from datetime import date, datetime
import logging
from pathlib import Path

from fastapi import HTTPException
from jinja2 import Environment, FileSystemLoader, Template

from src.app.config import settings
from src.app.main import app
from src.app.services.plan_loader import load_plan_from_file
from src.app.services.plan_presenter import prepare_plan_presentation

logger = logging.getLogger(__name__)

# Initialize Jinja2 environment locally
template_dir = Path(__file__).parent.parent / "templates"
jinja_env = Environment(
    loader=FileSystemLoader(str(template_dir)),
    autoescape=True,
)


@app.get("/")
async def get_annual_board():
    """Render annual board planning view.

    Loads plan file, prepares presentation data, and renders Jinja2 template.

    Returns:
        HTML rendered page with annual timeline view
    """
    try:
        # Determine plan file path
        plan_file = settings.data_dir / "annual_plan.yaml"

        # Try to load plan
        try:
            plan = load_plan_from_file(plan_file)
            start_time = datetime.now()

            # Get today's date
            today = date.today()

            # Prepare presentation data
            presentation = prepare_plan_presentation(plan, today)

            prep_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"Plan presentation prepared in {prep_time:.2f}s")

        except FileNotFoundError:
            # No plan file yet - show placeholder
            presentation = {
                "year": 2026,
                "project_name": "Annual Plan Viewer",
                "timezone": settings.timezone,
                "assignees": [],
                "timeline_rows": [],
                "task_count": 0,
                "assignee_count": 0,
                "error": f"Plan file not found at {plan_file}. Create annual_plan.yaml in {settings.data_dir}/ or set DATA_DIR.",
            }
        except ValueError as e:
            # Validation error
            presentation = {
                "year": 2026,
                "project_name": "Annual Plan Viewer",
                "timezone": settings.timezone,
                "assignees": [],
                "timeline_rows": [],
                "task_count": 0,
                "assignee_count": 0,
                "error": f"Plan file validation error: {e}",
            }
            logger.error(f"Plan validation error: {e}")

        # Render template
        template = jinja_env.get_template("annual_board.html")
        html_content = template.render(**presentation)

        return _html_response(html_content)

    except Exception as e:
        logger.error(f"Error rendering annual board: {e}", exc_info=True)
        error_html = """<!DOCTYPE html>
<html>
<head><title>Error</title></head>
<body>
<h1>Error Loading Annual Plan</h1>
<p>An error occurred while loading the plan.</p>
</body>
</html>"""
        return _html_response(error_html, status_code=500)


def _html_response(content: str, status_code: int = 200):
    """Create HTML response with proper headers.

    Args:
        content: HTML content to return
        status_code: HTTP status code

    Returns:
        FastAPI response with HTML content-type
    """
    from fastapi import Response

    return Response(content=content, status_code=status_code, media_type="text/html")

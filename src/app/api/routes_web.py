"""Web routes for Annual Plan Viewer.

Handles HTML rendering and view endpoints.
"""

import logging
from datetime import date, datetime

from fastapi import Response
from jinja2 import Environment, FileSystemLoader

from src.app.config import settings
from src.app.domain.timeline import build_month_labels
from src.app.main import app
from src.app.services.plan_loader import load_plan_from_file
from src.app.services.plan_presenter import prepare_plan_presentation

logger = logging.getLogger(__name__)

# Initialize Jinja2 environment locally
jinja_env = Environment(
    loader=FileSystemLoader(str(settings.template_dir)),
    autoescape=True,
)
jinja_env.globals["app_name"] = settings.app_name
jinja_env.globals["static_url_path"] = settings.static_url_path


@app.get("/")
async def get_annual_board():
    """Render annual board planning view.

    Loads plan file, prepares presentation data, and renders Jinja2 template.

    Returns:
        HTML rendered page with annual timeline view
    """
    try:
        # Determine plan file path
        plan_file = settings.plan_file

        # Try to load plan
        try:
            plan = load_plan_from_file(plan_file)
            start_time = datetime.now()

            # Get today's date
            today = date.today()

            # Prepare presentation data
            presentation = prepare_plan_presentation(plan, today, settings.timeline_start_month)

            prep_time = (datetime.now() - start_time).total_seconds()
            logger.info("Plan presentation prepared in %.2fs", prep_time)

        except FileNotFoundError:
            # No plan file yet - show placeholder
            presentation = {
                "year": date.today().year,
                "project_name": settings.app_name,
                "timezone": settings.timezone,
                "month_labels": build_month_labels(settings.timeline_start_month),
                "assignees": [],
                "timeline_rows": [],
                "task_count": 0,
                "assignee_count": 0,
                "error": f"Plan file not found at {plan_file}. Create {settings.plan_filename} in {settings.data_dir}/ or set DATA_DIR.",
            }
        except ValueError as exc:
            # Validation error
            presentation = {
                "year": date.today().year,
                "project_name": settings.app_name,
                "timezone": settings.timezone,
                "month_labels": build_month_labels(settings.timeline_start_month),
                "assignees": [],
                "timeline_rows": [],
                "task_count": 0,
                "assignee_count": 0,
                "error": f"Plan file validation error: {exc}",
            }
            logger.error("Plan validation error: %s", exc)

        # Render template
        template = jinja_env.get_template("annual_board.html")
        html_content = template.render(**presentation)

        return _html_response(html_content)

    except Exception as exc:
        logger.error("Error rendering annual board: %s", exc, exc_info=True)
        error_html = f"""<!DOCTYPE html>
<html>
    <head><title>{settings.app_name} Error</title></head>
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
    return Response(content=content, status_code=status_code, media_type="text/html")

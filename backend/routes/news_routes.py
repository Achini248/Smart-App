# backend/routes/news_routes.py
# Smart Harvest — News Routes
# Public endpoint: no auth required (guest users can see news on home screen)

from flask import Blueprint, request, current_app
from utils.helpers import success, error
from services.news_service import NewsService

news_bp = Blueprint("news", __name__, url_prefix="/api/news")


@news_bp.route("", methods=["GET"])
def get_news():
    """
    GET /api/news
    Returns agriculture news items.
    No auth required — visible to guest users on the home screen.
    """
    try:
        limit = min(int(request.args.get("limit", 6)), 10)
        items = NewsService.get_news(limit)
        
        current_app.logger.debug(f"Fetched {len(items)} news items (limit={limit})")
        return success({"news": items, "count": len(items)})
    except Exception as e:
        current_app.logger.error(f"❌ Error in GET /api/news: {str(e)}", exc_info=True)
        return error(f"Failed to fetch news: {str(e)}", 500)


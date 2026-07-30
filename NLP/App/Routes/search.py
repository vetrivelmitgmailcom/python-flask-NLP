from flask.views import MethodView
from flask_smorest import Blueprint, abort
from werkzeug.exceptions import HTTPException
from App.Helper import parse_search
from App.Schemas.search import (
    SearchQuerySchema,
    SearchBodySchema,
    SearchSuccessResponseSchema,
)
from App.Schemas.common import ErrorResponseSchema
from App.Services import get_logger

search_blp = Blueprint(
    "search",
    __name__,
    description="NLP-powered fuzzy search for Komatsu documents and products",
)
logger = get_logger(__name__)


@search_blp.route("/search")
class SearchResource(MethodView):
    """Search endpoint for fuzzy-matching text against documents and products."""

    @search_blp.arguments(SearchQuerySchema, location="query")
    @search_blp.response(200, SearchSuccessResponseSchema)
    @search_blp.alt_response(400, schema=ErrorResponseSchema, description="Missing or invalid input")
    @search_blp.alt_response(500, schema=ErrorResponseSchema, description="Internal server error")
    def get(self, args):
        """Search via query parameter (GET /api/search?input=...)"""
        try:
            text = args.get("input")
            if not text or not text.strip() or not text.strip('"').strip():
                abort(400, message="Please pass a non-empty input on the query string")
            list_of_matches = parse_search(text.strip())
            return {"Matches": list_of_matches}
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("Search GET request failed; Error : %s", e)
            abort(500, message="Something went wrong, please contact admin")

    @search_blp.arguments(SearchBodySchema, location="json")
    @search_blp.response(200, SearchSuccessResponseSchema)
    @search_blp.alt_response(400, schema=ErrorResponseSchema, description="Missing or invalid input")
    @search_blp.alt_response(500, schema=ErrorResponseSchema, description="Internal server error")
    def post(self, json_data):
        """Search via JSON body (POST /api/search)"""
        try:
            text = json_data.get("input")
            if not text or not text.strip() or not text.strip('"').strip():
                abort(400, message="Please pass a non-empty input in the request body")
            list_of_matches = parse_search(text.strip())
            return {"Matches": list_of_matches}
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("Search POST request failed; Error : %s", e)
            abort(500, message="Something went wrong, please contact admin")
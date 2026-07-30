from marshmallow import Schema, fields


class SearchQuerySchema(Schema):
    """Schema for GET request query parameters."""
    input = fields.String(required=True, metadata={"description": "The search text input"})


class SearchBodySchema(Schema):
    """Schema for POST request JSON body."""
    input = fields.String(required=True, metadata={"description": "The search text input"})


class SearchSuccessResponseSchema(Schema):
    """Schema for successful search response."""
    Matches = fields.List(fields.Raw(), metadata={"description": "List of fuzzy-matched results"})
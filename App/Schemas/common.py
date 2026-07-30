from marshmallow import Schema, fields


class ErrorResponseSchema(Schema):
    """Common schema for error responses across all API endpoints."""
    code = fields.Integer(metadata={"description": "HTTP status code"})
    error = fields.String(metadata={"description": "Error type"})
    message = fields.String(metadata={"description": "User-friendly error message"})
    status = fields.String(metadata={"description": "HTTP status text"})

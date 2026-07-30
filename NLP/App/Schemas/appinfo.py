from marshmallow import Schema, fields


class PythonInfoSchema(Schema):
    executable = fields.String(metadata={"description": "Python executable path"})
    version = fields.String(metadata={"description": "Python version"})
    PYTHONPATH = fields.String(metadata={"description": "PYTHONPATH environment variable"})


class PlatformInfoSchema(Schema):
    platform = fields.String(metadata={"description": "OS platform string"})
    hostname = fields.String(metadata={"description": "Machine hostname"})


class GunicornInfoSchema(Schema):
    pid = fields.Integer(metadata={"description": "Process ID"})
    PORT = fields.String(metadata={"description": "Port number"})


class AppDetailsSchema(Schema):
    cwd = fields.String(metadata={"description": "Current working directory"})
    __file__ = fields.String(data_key="__file__", metadata={"description": "Module file path"})


class WebsiteInfoSchema(Schema):
    WEBSITE_SITE_NAME = fields.String(metadata={"description": "Azure website name"})
    WEBSITE_HOSTNAME = fields.String(metadata={"description": "Azure website hostname"})


class AppInfoResponseSchema(Schema):
    """Full app-info response schema."""
    python = fields.Nested(PythonInfoSchema())
    platform = fields.Nested(PlatformInfoSchema())
    gunicorn = fields.Nested(GunicornInfoSchema())
    app = fields.Nested(AppDetailsSchema())
    website = fields.Nested(WebsiteInfoSchema())

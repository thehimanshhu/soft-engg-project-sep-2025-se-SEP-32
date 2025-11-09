# swagger_config.py

from flasgger import Swagger

def init_swagger(app):
    """Initialize Swagger (YAML-only) for the Flask app."""

    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "GenHire",
            "description": "REST APIs for Authentication, Google OAuth, and Role-based Access.",
            "version": "1.0.0",
            "contact": {
                "name": "Team 32",
            },
        },
        "basePath": "/",
        "schemes": ["http"],
        "securityDefinitions": {
            "BearerAuth": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "Enter: Bearer <token>",
            }
        },
        "security": [{"BearerAuth": []}],
    }

    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": "apispec_yaml",
                "route": "/apispec.yaml",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            },
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/docs/",
    }

    Swagger(app, config=swagger_config, template=swagger_template)

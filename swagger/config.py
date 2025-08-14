from flasgger import Swagger

def init_swagger(app):
    template = {
        "swagger": "2.0",
        "info": {
            "title": "Task Manager API",
            "description": "API documentation for the Task Manager project",
            "version": "1.0.0"
        },
        "basePath": "/",
        "schemes": [
            "http",
            "https"
        ]
    }

    # Point to YAML files
    swagger = Swagger(app, template=template)
    return swagger

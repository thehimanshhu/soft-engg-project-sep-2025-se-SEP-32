from flask import Flask ,jsonify
from application.models import db,User,Role
from application.config import LocalDevelopmentConfig
from flask_migrate import Migrate
from flask_security import SQLAlchemyUserDatastore , Security
from flask_cors import CORS
from authlib.integrations.flask_client import OAuth
from application.swagger_config import init_swagger

from sqlalchemy import text
def create_app():
    app=Flask(__name__)
    app.config.from_object(LocalDevelopmentConfig)
    db.init_app(app)
    init_swagger(app)
    Migrate(app,db)
    CORS(app)
    datastore = SQLAlchemyUserDatastore(db,User,Role)
    app.security = Security(app, datastore=datastore , register_blueprint=False)


    @app.security.unauthn_handler
    def unautn_handler(reason,headers):
        response_body = {
            "error": {
                "status_code": 401,
                "type": "AuthenticationError",
                "message": "Access denied due to invalid or missing credentials.",
                "details": str(reason)
            }
        }
        return jsonify(response_body), 401
    
    @app.security.unauthz_handler
    def unautz_handler(func_name,params):
        response_body = {
            "error": {
                "status_code": 403,
                "type": "AuthorizationError",
                "message": "Forbidden. You do not have the required permissions for this resource."
            }
        }
        return jsonify(response_body), 403
    app.app_context().push()
    return app

app = create_app()

from application.routes import *
from application.support.routes import *
from application.chatagent.routes import *
# from application.create_initial_data import create_initial_data
from application.seed_data import create_seed_data
if __name__ =="__main__":
    # create_initial_data()
    create_seed_data()
    app.run(debug=True)
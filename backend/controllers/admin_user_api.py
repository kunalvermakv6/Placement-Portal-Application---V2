from flask_restful import Resource
from flask import request
from flask_security import auth_token_required, roles_required
from controllers.database import db
from controllers.model import Users
from controllers.cache_utils import clear_all_cache


class AdminUserBlacklistAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def put(self, user_id):
        user = Users.query.get(user_id)

        if not user:
            return {"message": "User not found."}, 404

        # Get the desired status from the request body
        data = request.get_json()
        # Default to True if not provided to maintain backward compatibility
        block_status = data.get("is_blacklisted", True) 

        user.is_blacklisted = block_status
        db.session.commit() # Save changes to mad.db
        clear_all_cache()

        status_text = "blacklisted" if block_status else "unblocked"
        return {
            "message": f"User {status_text} successfully."
        }, 200

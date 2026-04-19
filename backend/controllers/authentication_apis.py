from flask_restful import Resource
from flask import request, jsonify,make_response
from flask_security import utils, auth_token_required, roles_required

from controllers.user_datastore import user_datastore
from controllers.model import CompanyProfile, StudentProfile, Users
from controllers.database import db

class LoginAPI(Resource):
    def post(self):
        login_credentials = request.get_json(force=True)


        if not login_credentials:
            result = {
                "message": "Login credentials are required."
            }
            return make_response(jsonify(result), 400)
        
        email = login_credentials.get("email")
        password = login_credentials.get("password")

        if not email or not password:
            result = {
                "message": "Both email and password are required."
            }
            return make_response(jsonify(result), 400)
        
        user = user_datastore.find_user(email=email)
        
        if not user:
            result = {
                "message": "User not found."
            }
            return make_response(jsonify(result), 404)
        
        if not utils.verify_password(password, user.password):
            result = {
                "message": "Invalid password."
            }
            return make_response(jsonify(result), 401)
        
        if user.is_blacklisted:
            result = {
                "message": "Your account has been blacklisted. Please contact support for assistance."
            }
            return make_response(jsonify(result), 403)
        
        auth_token = user.get_auth_token()
        utils.login_user(user)

        response = {
            "message": "Login successful.",
            "user_details": {
                "id": user.id,
                "email": user.email,
                "roles": [role.name for role in user.roles],
                "auth_token": auth_token,
                "profile_completed": user.profile_completed
            }  
        }

        return make_response(jsonify(response), 200)
    
class LogoutAPI(Resource):
    @auth_token_required
    #@roles_required('user', 'admin')
    def post(self):
        utils.logout_user()
        result = {
            "message": "Logout successful."
        }
        return make_response(jsonify(result), 200)
    
class RegisterAPI(Resource):
    def post(self):
        registration_data = request.get_json()

        if not registration_data:
            result = {
                "message": "Registration data is required."
            }
            return make_response(jsonify(result), 400)
        
        email = registration_data.get("email")
        password = registration_data.get("password")
        role = registration_data.get("role", "user")
        name = registration_data.get("name")

        if not email or not password or not role:
            result = {
                "message": "Both email, password and role are required."
            }
            return make_response(jsonify(result), 400)
        
        if user_datastore.find_user(email=email):
            result = {
                "message": "Email already registered."
            }
            return make_response(jsonify(result), 409)
        

        user_datastore.create_user(email=email, password=utils.hash_password(password), roles=[user_datastore.find_or_create_role(name=role)])
        db.session.commit()
        if role == "student":
            student_profile = StudentProfile(user_id=user_datastore.find_user(email=email).id,full_name=name)
            db.session.add(student_profile)

        elif role == "company":
            company_profile = CompanyProfile(user_id=user_datastore.find_user(email=email).id,company_name=name)
            db.session.add(company_profile)

        db.session.commit()
        result = {
            "message": "Registration successful. Please log in to continue."
        }
        return make_response(jsonify(result), 201)
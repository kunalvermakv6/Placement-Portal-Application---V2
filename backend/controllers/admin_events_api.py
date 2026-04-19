# controllers/admin_events_api.py
from flask import Response
from flask_restful import Resource
from flask_security import auth_token_required, roles_required
import json
import queue

event_queue = queue.Queue()

def push_event(event_type, data):
    event_queue.put({
        "type": event_type,
        "data": data
    })

class AdminEventsAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def get(self):

        def stream():
            while True:
                event = event_queue.get()
                yield f"data: {json.dumps(event)}\n\n"

        return Response(stream(), mimetype="text/event-stream")
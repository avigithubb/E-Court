import json
from extensions import db

class Court(db.Model):
    __tablename__ = "court"
    
    id = db.Column(db.Integer, primary_key=True)
    query = db.Column(db.JSON, nullable=False)
    response = db.Column(db.JSON, nullable=False)

    def set_query_name(self, value):
        self.query = value if isinstance(value, dict) else json.loads(value)

    def get_query_name(self):
        return self.query or {}

    def set_query_result(self, value):
        self.response = value if isinstance(value, dict) else json.loads(value)

    def get_query_result(self):
        return self.response or {}



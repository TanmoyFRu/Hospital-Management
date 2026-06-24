import json
import tornado.web
from app.mongo import serialize_mongo_doc

class DepartmentListHandler(tornado.web.RequestHandler):
    @property
    def db(self):
        return self.application.db

    async def get(self):
        cursor = self.db.departments.find({})
        departments = await cursor.to_list(length=None)
        departments = [serialize_mongo_doc(dep) for dep in departments]
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({"success": True, "departments": departments}))

    async def post(self):
        try:
            body = json.loads(self.request.body)
        except Exception:
            self.set_status(400)
            self.write(json.dumps({"error": "Invalid JSON"}))
            return
            
        name = body.get("name")
        if not name:
            self.set_status(400)
            self.write(json.dumps({"error": "Missing 'name' field"}))
            return
            
        # check if it already exists
        existing_dep = await self.db.departments.find_one({"name": {"$regex": f"^{name}$", "$options": "i"}})
        if existing_dep:
            self.set_status(400)
            self.write(json.dumps({"error": "Department already exists"}))
            return
        
        result = await self.db.departments.insert_one({"name": name})
        self.set_status(201)
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({"success": True, "id": str(result.inserted_id), "name": name}))

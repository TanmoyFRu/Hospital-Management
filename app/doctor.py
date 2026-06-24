import json
import tornado.web
from app.mongo import serialize_mongo_doc
from app.utils import normalize_date

class DoctorScheduleHandler(tornado.web.RequestHandler):
    @property
    def db(self):
        return self.application.db

    async def get(self):
        doctor = self.get_argument("doctor", None)
        raw_date = self.get_argument("date", None)
        
        if not doctor or not raw_date:
            self.set_status(400)
            self.write(json.dumps({"error": "Missing 'doctor' or 'date' parameters"}))
            return
            
        try:
            date = normalize_date(raw_date)
        except ValueError:
            self.set_status(400)
            self.write(json.dumps({"error": "Invalid date format."}))
            return
            
        query = {
            "doctor": {"$regex": doctor, "$options": "i"},
            "date": date
        }
        
        cursor = self.db.appointments.find(query)
        appointments = await cursor.to_list(length=None)
        
        patients = []
        for appt in appointments:
            appt = serialize_mongo_doc(appt)
            patients.append({
                "id": appt["id"],
                "name": appt["patient"]
            })
            
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "success": True,
            "doctor": doctor,
            "date": date,
            "total_patients": len(patients),
            "patients": patients
        }))

class DoctorListHandler(tornado.web.RequestHandler):
    @property
    def db(self):
        return self.application.db

    async def get(self):
        cursor = self.db.doctors.find({})
        doctors = await cursor.to_list(length=None)
        doctors = [serialize_mongo_doc(doc) for doc in doctors]
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({"success": True, "doctors": doctors}))

    async def post(self):
        try:
            body = json.loads(self.request.body)
        except Exception:
            self.set_status(400)
            return self.write(json.dumps({"error": "Invalid JSON"}))
            
        name = body.get("name")
        department = body.get("department")
            
        if not name:
            self.set_status(400)
            return self.write(json.dumps({"error": "Missing 'name' field"}))
            
        if not department:
            self.set_status(400)
            return self.write(json.dumps({"error": "provide the department"}))
            
        # Check if department exists
        dep_record = await self.db.departments.find_one({"name": {"$regex": f"^{department}$", "$options": "i"}})
        if not dep_record:
            self.set_status(400)
            return self.write(json.dumps({"error": "Department does not exist"}))
        
        result = await self.db.doctors.insert_one({
            "name": name,
            "department": dep_record["name"] # use the canonical name from DB
        })
        self.set_status(201)
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "success": True, 
            "id": str(result.inserted_id), 
            "name": name,
            "department": dep_record["name"]
        }))

import json
import tornado.web
from app.mongo import serialize_mongo_doc
from app.utils import normalize_date

class AppointmentListHandler(tornado.web.RequestHandler):
    
    @property
    def db(self):
        return self.application.db
    
    async def get(self):
        search_doctor = self.get_argument("doctor", None)
        
        query = {}
        if search_doctor:
            query["doctor"] = {"$regex": search_doctor, "$options": "i"}
            
        cursor = self.db.appointments.find(query)
        appointments = await cursor.to_list(length=None)
        
        # Attach department to each appointment by querying the doctors collection
        enriched_appointments = []
        for appt in appointments:
            appt = serialize_mongo_doc(appt)
            doctor_name = appt.get("doctor")
            doc_record = await self.db.doctors.find_one({"name": {"$regex": f"^{doctor_name}$", "$options": "i"}})
            if doc_record and "department" in doc_record:
                appt["department"] = doc_record["department"]
            else:
                appt["department"] = "Unknown" # fallback
            enriched_appointments.append(appt)
            
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "success": True, 
            "count": len(enriched_appointments),
            "appointments": enriched_appointments
        }))

    async def post(self):
        try:
            body = json.loads(self.request.body)
        except Exception:
            self.set_status(400)
            self.write(json.dumps({"error": "Invalid JSON"}))
            return
            
        doctor = body.get("doctor")
        patient = body.get("patient")
        raw_date = body.get("date")

        if not doctor or not patient or not raw_date:
            self.set_status(400)
            self.write(json.dumps({"error": "Missing required fields. 'doctor', 'patient', and 'date' are required."}))
            return
            
        try:
            date = normalize_date(raw_date)
        except ValueError:
            self.set_status(400)
            self.write(json.dumps({"error": "Invalid date format. Supported formats include YYYY-MM-DD, DD.MM.YYYY, DD-MM-YYYY, etc."}))
            return

        doctor_record = await self.db.doctors.find_one({"name": {"$regex": f"^{doctor}$", "$options": "i"}})
        if not doctor_record:
            self.set_status(400)
            self.write(json.dumps({"error": "Doctor does not exist in the system."}))
            return

        existing_appt = await self.db.appointments.find_one({
            "patient": {"$regex": f"^{patient}$", "$options": "i"},
            "doctor": {"$regex": f"^{doctor}$", "$options": "i"},
            "date": date
        })
        if existing_appt:
            self.set_status(400)
            self.write(json.dumps({"error": "Patient already has an appointment booked with this doctor on this date."}))
            return
            
        new_appointment = {
            "doctor": doctor,
            "patient": patient,
            "date": date
        }
        
        result = await self.db.appointments.insert_one(new_appointment)
        
        new_appointment["id"] = str(result.inserted_id)
        new_appointment.pop("_id", None)
        
        self.set_status(201)
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "success": True, 
            "message": "Appointment created in DB!", 
            "appointment": new_appointment
        }))

class AllDetailsHandler(tornado.web.RequestHandler):
    @property
    def db(self):
        return self.application.db

    async def get(self):
        # Get doctors from the doctors collection to include their real DB ID
        docs_cursor = self.db.doctors.find({})
        doctors_raw = await docs_cursor.to_list(length=None)
        doctors = [{"id": str(d["_id"]), "name": d["name"]} for d in doctors_raw]
        
        # Get unique patients using an aggregation pipeline to grab an ID
        pipeline = [
            {"$group": {"_id": "$patient", "id": {"$first": "$_id"}}}
        ]
        pat_cursor = self.db.appointments.aggregate(pipeline)
        patients_raw = await pat_cursor.to_list(length=None)
        patients = [{"id": str(p["id"]), "name": p["_id"]} for p in patients_raw]
        
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "success": True,
            "doctors": doctors,
            "patients": patients
        }))

class AppointmentsByDateHandler(tornado.web.RequestHandler):
    @property
    def db(self):
        return self.application.db

    async def get(self):
        raw_date = self.get_argument("date", None)
        if not raw_date:
            self.set_status(400)
            self.write(json.dumps({"error": "Missing 'date' parameter"}))
            return
            
        try:
            date = normalize_date(raw_date)
        except ValueError:
            self.set_status(400)
            self.write(json.dumps({"error": "Invalid date format."}))
            return
            
        query = {"date": date}
        cursor = self.db.appointments.find(query)
        appointments = await cursor.to_list(length=None)
        
        results = []
        for appt in appointments:
            appt = serialize_mongo_doc(appt)
            
            # optionally, include department here as well
            doctor_name = appt.get("doctor")
            doc_record = await self.db.doctors.find_one({"name": {"$regex": f"^{doctor_name}$", "$options": "i"}})
            dept = doc_record["department"] if (doc_record and "department" in doc_record) else "Unknown"
            
            results.append({
                "id": appt["id"],
                "doctor": appt["doctor"],
                "department": dept,
                "patient": appt["patient"],
                "date": appt["date"]
            })
            
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "success": True,
            "date": date,
            "count": len(results),
            "appointments": results
        }))


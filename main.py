import asyncio
import tornado.web
import motor.motor_asyncio
from app.appointment import AppointmentListHandler, AllDetailsHandler, AppointmentsByDateHandler
from app.openapi import OpenAPIHandler
from app.docs import DocsHandler
from app.doctor import DoctorScheduleHandler, DoctorListHandler
from app.department import DepartmentListHandler

def make_app():
    app = tornado.web.Application([
        (r"/appointments", AppointmentListHandler),
        (r"/appointments-by-date", AppointmentsByDateHandler),
        (r"/openapi.json", OpenAPIHandler),
        (r"/docs", DocsHandler),
        (r"/doctor-schedule", DoctorScheduleHandler),
        (r"/all-details", AllDetailsHandler),
        (r"/doctors", DoctorListHandler),
        (r"/departments", DepartmentListHandler),
    ], debug=True)
    
    client = motor.motor_asyncio.AsyncIOMotorClient("mongodb://localhost:27017")
    app.db = client["self_clinic_db"]
    return app

async def main():
    app = make_app()
    app.listen(8890) 
    print("Hospital API (MongoDB Version) is running on http://localhost:8890")
    print("Test it: curl http://localhost:8890/appointments")
    print("Filter:  curl http://localhost:8890/appointments?doctor=smith")
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())

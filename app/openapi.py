import json
import tornado.web

OPENAPI_SPEC = {
    "openapi": "3.0.0",
    "info": {
        "title": "Hospital Management API",
        "version": "1.0.0",
        "description": "API for managing hospital appointments."
    },
    "paths": {
        "/appointments": {
            "get": {
                "summary": "Get all appointments",
                "parameters": [
                    {
                        "name": "doctor",
                        "in": "query",
                        "required": False,
                        "schema": {
                            "type": "string"
                        },
                        "description": "Filter by doctor name"
                    }
                ],
                "responses": {
                    "200": {
                        "description": "A list of appointments",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "success": {"type": "boolean"},
                                        "count": {"type": "integer"},
                                        "appointments": {
                                            "type": "array",
                                            "items": {
                                                "type": "object",
                                                "properties": {
                                                    "id": {"type": "string"},
                                                    "doctor": {"type": "string"},
                                                    "patient": {"type": "string"},
                                                    "date": {"type": "string"}
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "post": {
                "summary": "Create an appointment",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "doctor": {"type": "string"},
                                    "patient": {"type": "string"},
                                    "date": {"type": "string"}
                                }
                            }
                        }
                    }
                },
                "responses": {
                    "201": {
                        "description": "Appointment created successfully"
                    },
                    "400": {
                        "description": "Invalid JSON, Missing Fields, Doctor does not exist, or Double Booking"
                    }
                }
            }
        },
        "/doctor-schedule": {
            "get": {
                "summary": "Get doctor's schedule on a specific date",
                "parameters": [
                    {
                        "name": "doctor",
                        "in": "query",
                        "required": True,
                        "schema": {
                            "type": "string"
                        },
                        "description": "Exact or partial doctor name"
                    },
                    {
                        "name": "date",
                        "in": "query",
                        "required": True,
                        "schema": {
                            "type": "string"
                        },
                        "description": "The date of the schedule (e.g., 2023-01-01)"
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Schedule with patient details",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "success": {"type": "boolean"},
                                        "doctor": {"type": "string"},
                                        "date": {"type": "string"},
                                        "total_patients": {"type": "integer"},
                                        "patients": {
                                            "type": "array",
                                            "items": {
                                                "type": "object",
                                                "properties": {
                                                    "id": {"type": "string"},
                                                    "name": {"type": "string"}
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "400": {
                        "description": "Missing doctor or date parameter"
                    }
                }
            }
        },
        "/all-details": {
            "get": {
                "summary": "Get all unique doctors and patients",
                "responses": {
                    "200": {
                        "description": "Lists of all doctors and patients",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "success": {"type": "boolean"},
                                        "doctors": {
                                            "type": "array",
                                            "items": {
                                                "type": "object",
                                                "properties": {
                                                    "id": {"type": "string"},
                                                    "name": {"type": "string"}
                                                }
                                            }
                                        },
                                        "patients": {
                                            "type": "array",
                                            "items": {
                                                "type": "object",
                                                "properties": {
                                                    "id": {"type": "string"},
                                                    "name": {"type": "string"}
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/doctors": {
            "get": {
                "summary": "Get all registered doctors",
                "responses": {
                    "200": {
                        "description": "A list of doctors",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "success": {"type": "boolean"},
                                        "doctors": {
                                            "type": "array",
                                            "items": {"type": "object"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "post": {
                "summary": "Register a new doctor",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"}
                                }
                            }
                        }
                    }
                },
                "responses": {
                    "201": {
                        "description": "Doctor created successfully"
                    },
                    "400": {
                        "description": "Missing name field or department"
                    }
                }
            }
        },
        "/departments": {
            "get": {
                "summary": "Get all departments",
                "responses": {
                    "200": {
                        "description": "A list of departments",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "success": {"type": "boolean"},
                                        "departments": {
                                            "type": "array",
                                            "items": {"type": "object"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "post": {
                "summary": "Create a new department",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"}
                                }
                            }
                        }
                    }
                },
                "responses": {
                    "201": {
                        "description": "Department created successfully"
                    },
                    "400": {
                        "description": "Missing name field or department already exists"
                    }
                }
            }
        },
        "/appointments-by-date": {
            "get": {
                "summary": "Filter appointments by date",
                "parameters": [
                    {
                        "name": "date",
                        "in": "query",
                        "required": True,
                        "schema": {
                            "type": "string"
                        },
                        "description": "Date to filter appointments (e.g. 2026-06-25)"
                    }
                ],
                "responses": {
                    "200": {
                        "description": "List of appointments on the specified date",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "success": {"type": "boolean"},
                                        "date": {"type": "string"},
                                        "count": {"type": "integer"},
                                        "appointments": {
                                            "type": "array",
                                            "items": {"type": "object"}
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "400": {
                        "description": "Missing date parameter"
                    }
                }
            }
        }
    }
}

class OpenAPIHandler(tornado.web.RequestHandler):
    def get(self):
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps(OPENAPI_SPEC))

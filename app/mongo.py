def serialize_mongo_doc(doc):
    doc["id"] = str(doc.pop("_id"))
    return doc

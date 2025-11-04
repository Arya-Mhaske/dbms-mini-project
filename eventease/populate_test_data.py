from pymongo import MongoClient
client = MongoClient(
        "mongodb+srv://neerajKharde:NGTPK6494Q@cluster0.hvivdfy.mongodb.net/EventEase?retryWrites=true&w=majority&appName=Cluster0"
    )
db = client["EventEase"]
print(db.judges.count_documents({}))
print(db.participants.count_documents({}))
print(db.teams.count_documents({}))
print(db.equipment.count_documents({}))

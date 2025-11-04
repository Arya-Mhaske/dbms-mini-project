from pymongo import MongoClient
from datetime import datetime

# 1. Connect to MongoDB
client = MongoClient("mongodb+srv://neerajKharde:NGTPK6494Q@cluster0.hvivdfy.mongodb.net/EventEase?retryWrites=true&w=majority&appName=Cluster0")
db = client["EventEase"]

# 2. Collections & Sample Documents

# Participant
db.participants.insert_one({
    "id": 1,
    "regno": "PICT123",
    "fname": "Arya",
    "lname": "Mhaske",
    "college_name": "PICT Pune",
    "department": "Computer Engg",
    "year": 3,
    "dateofbirth": datetime(2003, 7, 15),
    "ename": "Hackathon 2025",  # FK → Event
    "team_id": "T101"           # FK → Team
})

# Volunteer
db.volunteers.insert_one({
    "id": 1,
    "fname": "Sanya",
    "lname": "Patil",
    "regno": "PICT567",
    "role": "Registration Desk",
    "assigned_to_team": "T101",     # FK → Team
    "assigned_to_judge": 1,         # FK → Judge
    "department": "IT",
    "academic_year": 2,
    "rollno": "21IT102",
    "college_name": "PICT Pune"
})

# Judge
db.judges.insert_one({
    "id": 1,
    "fname": "Rahul",
    "lname": "Mehta",
    "regno": "JUDGE001",
    "ename": "Hackathon 2025"  # FK → Event
})

# Team
db.teams.insert_one({
    "team_id": "T101",
    "team_name": "Code Ninjas",
    "event_id": 1  # FK → Event
})

# Sponsor
db.sponsors.insert_one({
    "id": 1,
    "cname": "Haldiram's",
    "sponsor_title": "Gold Sponsor",
    "ename": "Hackathon 2025",   # FK → Event
    "college_name": "PICT Pune",
    "sponsorship_kind": "Monetary",
    "payment_status": "Paid",
    "tier_id": 1  # FK → SponsorTier
})

# SponsorTier
db.sponsor_tiers.insert_one({
    "id": 1,
    "tier_id": "TIER1",
    "tier_name": "Gold",
    "benefits": ["Logo on banners", "On-stage mention"],
    "provisions": ["10 passes", "Stall space"]
})

# Event
db.events.insert_one({
    "id": 1,
    "ename": "Hackathon 2025",
    "edescription": "24-hour coding marathon",
    "startdate": datetime(2025, 10, 4),
    "enddate": datetime(2025, 10, 5),
    "status": "Upcoming",
    "venue_id": 1  # FK → Venue
})

# Venue
db.venues.insert_one({
    "id": 1,
    "capacity": 300,
    "address": "PICT Auditorium",
    "availability": True
})

# Performance
db.performances.insert_one({
    "id": 1,
    "starttime": datetime(2025, 10, 4, 18, 0),
    "endtime": datetime(2025, 10, 4, 19, 0),
    "pdescription": "Coding skit",
    "genre": "Drama",
    "status": "Scheduled",
    "participant": 1,  # FK → Participant
    "equipment": 1,    # FK → Equipment
    "ename": "Hackathon 2025"  # FK → Event
})

# Equipment
db.equipment.insert_one({
    "id": 1,
    "name": "Projector",
    "logistic_notes": "Needs HDMI adapter",
    "location": "Auditorium",
    "fragility": "High"
})

# EventAggregateBudget
db.event_budgets.insert_one({
    "id": 1,
    "allotted_amount": 500000,
    "organiser": 1,    # FK → Organiser
    "ename": 1,        # FK → Event
    "sponsor": 1       # FK → Sponsor
})

# Organiser
db.organisers.insert_one({
    "id": 1,
    "fname": "Neha",
    "lname": "Sharma",
    "designation": "Faculty Coordinator",
    "college_name": "PICT Pune",
    "department": "CSE"
})

# --- Join Tables ---

# JudgeTeam (M:N)
db.judge_team.insert_one({
    "judge_id": 1,
    "team_id": "T101"
})

# EventSponsor (M:N)
db.event_sponsor.insert_one({
    "event_id": 1,
    "sponsor_id": 1
})

# EventEquipment (M:N)
db.event_equipment.insert_one({
    "event_id": 1,
    "equipment_id": 1
})

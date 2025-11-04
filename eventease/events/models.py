from django.db import models

# Create your models here.
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


# -------------------
# Core Entities
# -------------------

@dataclass
class Participant:
    id: int
    regno: str
    fname: str
    lname: str
    college_name: str
    department: str
    year: int
    dateofbirth: datetime
    ename: str          # FK → Event
    team_id: str        # FK → Team


@dataclass
class Volunteer:
    id: int
    fname: str
    lname: str
    regno: str
    role: str
    assigned_to_team: Optional[str]  # FK → Team
    assigned_to_judge: Optional[int] # FK → Judge
    department: str
    academic_year: int
    rollno: str
    college_name: str


@dataclass
class Judge:
    id: int
    fname: str
    lname: str
    regno: str
    ename: str          # FK → Event


@dataclass
class Team:
    team_id: str
    team_name: str
    event_id: int       # FK → Event


@dataclass
class Sponsor:
    id: int
    cname: str
    sponsor_title: str
    ename: str          # FK → Event
    college_name: str
    sponsorship_kind: str
    payment_status: str
    tier_id: int        # FK → SponsorTier


@dataclass
class SponsorTier:
    id: int
    tier_id: str
    tier_name: str
    benefits: List[str]
    provisions: List[str]


@dataclass
class Event:
    id: int
    ename: str
    edescription: str
    startdate: datetime
    enddate: datetime
    status: str
    venue_id: int       # FK → Venue


@dataclass
class Venue:
    id: int
    capacity: int
    address: str
    availability: bool


@dataclass
class Performance:
    id: int
    starttime: datetime
    endtime: datetime
    pdescription: str
    genre: str
    status: str
    participant: int    # FK → Participant
    equipment: int      # FK → Equipment
    ename: str          # FK → Event


@dataclass
class Equipment:
    id: int
    name: str
    logistic_notes: str
    location: str
    fragility: str


@dataclass
class EventAggregateBudget:
    id: int
    allotted_amount: float
    organiser: int      # FK → Organiser
    ename: int          # FK → Event
    sponsor: int        # FK → Sponsor


@dataclass
class Organiser:
    id: int
    fname: str
    lname: str
    designation: str
    college_name: str
    department: str


# -------------------
# Join Tables
# -------------------

@dataclass
class JudgeTeam:
    judge_id: int
    team_id: str


@dataclass
class EventSponsor:
    event_id: int
    sponsor_id: int


@dataclass
class EventEquipment:
    event_id: int
    equipment_id: int

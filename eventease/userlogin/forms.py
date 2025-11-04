from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from datetime import datetime
from pymongo import MongoClient

# MongoDB connection
client = MongoClient("mongodb+srv://neerajKharde:NGTPK6494Q@cluster0.hvivdfy.mongodb.net/EventEase?retryWrites=true&w=majority&appName=Cluster0")
db = client["EventEase"]

# Helper functions to get choices from MongoDB
def get_event_choices():
    """Get all events for choice fields"""
    events = db.events.find({}, {"id": 1, "ename": 1})
    return [(event["id"], event["ename"]) for event in events]

def get_team_choices():
    """Get all teams for choice fields"""
    teams = db.teams.find({}, {"team_id": 1, "team_name": 1})
    return [(team["team_id"], f"{team['team_id']} - {team['team_name']}") for team in teams]

def get_judge_choices():
    """Get all judges for choice fields"""
    judges = db.judges.find({}, {"id": 1, "fname": 1, "lname": 1})
    return [(judge["id"], f"{judge['fname']} {judge['lname']}") for judge in judges]

def get_participant_choices():
    """Get all participants for choice fields"""
    participants = db.participants.find({}, {"id": 1, "fname": 1, "lname": 1})
    return [(participant["id"], f"{participant['fname']} {participant['lname']}") for participant in participants]

def get_equipment_choices():
    """Get all equipment for choice fields"""
    equipment = db.equipment.find({}, {"id": 1, "name": 1})
    return [(eq["id"], eq["name"]) for eq in equipment]

def get_venue_choices():
    """Get all venues for choice fields"""
    venues = db.venues.find({}, {"id": 1, "address": 1, "capacity": 1})
    return [(venue["id"], f"{venue['address']} (Capacity: {venue['capacity']})") for venue in venues]

def get_sponsor_choices():
    """Get all sponsors for choice fields"""
    sponsors = db.sponsors.find({}, {"id": 1, "cname": 1, "sponsor_title": 1})
    return [(sponsor["id"], f"{sponsor['cname']} - {sponsor['sponsor_title']}") for sponsor in sponsors]

def get_organiser_choices():
    """Get all organisers for choice fields"""
    organisers = db.organisers.find({}, {"id": 1, "fname": 1, "lname": 1})
    return [(organiser["id"], f"{organiser['fname']} {organiser['lname']}") for organiser in organisers]

def get_sponsor_tier_choices():
    """Get all sponsor tiers for choice fields"""
    tiers = db.sponsor_tiers.find({}, {"id": 1, "tier_name": 1})
    return [(tier["id"], tier["tier_name"]) for tier in tiers]

# ==============================
# User Registration Forms
# ==============================

class ParticipantForm(UserCreationForm):
    college_name = forms.CharField(max_length=100, label="College Name")
    department = forms.CharField(max_length=100, label="Department")
    year = forms.IntegerField(min_value=1, max_value=5, label="Academic Year")
    dateofbirth = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), label="Date of Birth")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'college_name', 'department', 'year', 'dateofbirth']

class VolunteerForm(UserCreationForm):
    department = forms.CharField(max_length=100, label="Department")
    academic_year = forms.IntegerField(min_value=1, max_value=5, label="Academic Year")
    rollno = forms.CharField(max_length=20, label="Roll Number")
    college_name = forms.CharField(max_length=100, label="College Name")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'department', 'academic_year', 'rollno', 'college_name']

class JudgeForm(UserCreationForm):
    ename = forms.ChoiceField(choices=get_event_choices, label="Event Name")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'ename']

class OrganiserForm(UserCreationForm):
    designation = forms.CharField(max_length=100, label="Designation")
    college_name = forms.CharField(max_length=100, label="College Name")
    department = forms.CharField(max_length=100, label="Department")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'designation', 'college_name', 'department']

# ==============================
# Event Management Forms
# ==============================

class EventForm(forms.Form):
    ename = forms.CharField(max_length=100, label="Event Name")
    edescription = forms.CharField(widget=forms.Textarea, label="Event Description")
    startdate = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}), label="Start Date")
    enddate = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}), label="End Date")
    status = forms.ChoiceField(choices=[
        ('upcoming', 'Upcoming'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled')
    ], label="Status")
    venue_id = forms.ChoiceField(choices=get_venue_choices, label="Venue")

class TeamForm(forms.Form):
    team_name = forms.CharField(max_length=100, label="Team Name")
    team_lead_participant_regno = forms.CharField(max_length=10, label="Team Lead Participant Registration Number")
    event_id = forms.ChoiceField(choices=get_event_choices, label="Event")
    team_description = forms.CharField(widget=forms.Textarea, required=False, label="Team Description")
    max_members = forms.IntegerField(min_value=2, max_value=10, initial=4, label="Maximum Team Members")

class JoinTeamForm(forms.Form):
    team_id = forms.ChoiceField(choices=get_team_choices, label="Select Team")
    event_id = forms.ChoiceField(choices=get_event_choices, label="Event")

# ==============================
# Sponsor Management Forms
# ==============================

class SponsorForm(forms.Form):
    cname = forms.CharField(max_length=100, label="Company Name")
    sponsor_title = forms.CharField(max_length=100, label="Sponsor Title")
    ename = forms.ChoiceField(choices=get_event_choices, label="Event Name")
    college_name = forms.CharField(max_length=100, label="College Name")
    sponsorship_kind = forms.ChoiceField(choices=[
        ('monetary', 'Monetary'),
        ('equipment', 'Equipment'),
        ('food', 'Food'),
        ('venue', 'Venue'),
        ('other', 'Other')
    ], label="Sponsorship Type")
    payment_status = forms.ChoiceField(choices=[
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled')
    ], label="Payment Status")
    tier_id = forms.ChoiceField(choices=get_sponsor_tier_choices, label="Sponsor Tier")

class SponsorTierForm(forms.Form):
    tier_id = forms.CharField(max_length=10, label="Tier ID")
    tier_name = forms.CharField(max_length=100, label="Tier Name")
    benefits = forms.CharField(widget=forms.Textarea, help_text="Enter benefits separated by commas", label="Benefits")
    provisions = forms.CharField(widget=forms.Textarea, help_text="Enter provisions separated by commas", label="Provisions")

# ==============================
# Performance Management Forms
# ==============================

class PerformanceForm(forms.Form):
    starttime = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}), label="Start Time")
    endtime = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}), label="End Time")
    pdescription = forms.CharField(widget=forms.Textarea, label="Performance Description")
    genre = forms.CharField(max_length=100, label="Genre")
    status = forms.ChoiceField(choices=[
        ('scheduled', 'Scheduled'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled')
    ], label="Status")
    participant = forms.ChoiceField(choices=get_participant_choices, label="Participant")
    equipment = forms.ChoiceField(choices=get_equipment_choices, label="Equipment")
    ename = forms.ChoiceField(choices=get_event_choices, label="Event Name")

# ==============================
# Equipment Management Forms
# ==============================

class EquipmentForm(forms.Form):
    name = forms.CharField(max_length=100, label="Equipment Name")
    logistic_notes = forms.CharField(widget=forms.Textarea, required=False, label="Logistic Notes")
    location = forms.CharField(max_length=200, label="Location")
    fragility = forms.ChoiceField(choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('fragile', 'Fragile')
    ], label="Fragility Level")

# ==============================
# Budget Management Forms
# ==============================

class EventBudgetForm(forms.Form):
    allotted_amount = forms.DecimalField(max_digits=10, decimal_places=2, label="Allotted Amount")
    organiser = forms.ChoiceField(choices=get_organiser_choices, label="Organiser")
    ename = forms.ChoiceField(choices=get_event_choices, label="Event")
    sponsor = forms.ChoiceField(choices=get_sponsor_choices, label="Sponsor")

# ==============================
# Join Table Forms
# ==============================

class JudgeTeamForm(forms.Form):
    judge_id = forms.ChoiceField(choices=get_judge_choices, label="Judge")
    team_id = forms.ChoiceField(choices=get_team_choices, label="Team")

class EventSponsorForm(forms.Form):
    event_id = forms.ChoiceField(choices=get_event_choices, label="Event")
    sponsor_id = forms.ChoiceField(choices=get_sponsor_choices, label="Sponsor")

class EventEquipmentForm(forms.Form):
    event_id = forms.ChoiceField(choices=get_event_choices, label="Event")
    equipment_id = forms.ChoiceField(choices=get_equipment_choices, label="Equipment")

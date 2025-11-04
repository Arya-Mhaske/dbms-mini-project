from django.shortcuts import render, redirect
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from pymongo import MongoClient
from datetime import datetime
from .forms import ParticipantForm, VolunteerForm, JudgeForm, OrganiserForm, TeamForm, JoinTeamForm
from .models import Participant, Volunteer, Judge, Team, Event

# Create your views here.x

# Registration numbers are stored in MongoDB 'lastregno' collection

# MongoDB connection
client = MongoClient("mongodb+srv://neerajKharde:NGTPK6494Q@cluster0.hvivdfy.mongodb.net/EventEase?retryWrites=true&w=majority&appName=Cluster0")
db = client["EventEase"]

# Helper functions to generate registration numbers
def get_next_participant_regno():
    """Generate next participant registration number from MongoDB lastregno collection"""
    # Get current participant regno from MongoDB
    lastregno_doc = db.lastregno.find_one()
    if not lastregno_doc:
        # Initialize if collection doesn't exist
        db.lastregno.insert_one({"LAST_PREGNO": "P1015", "LAST_TREGNO": "T1015", "LAST_JREGNO": "J1015", "LAST_VREGNO": "V1015"})
        lastregno_doc = db.lastregno.find_one()
    
    current_regno = lastregno_doc.get("LAST_PREGNO", "P1015")
    numeric_part = int(current_regno[1:])  # Remove 'P' and convert to int
    numeric_part += 1
    new_regno = f"P{numeric_part}"
    
    # Check if this regno already exists in Django database
    while Participant.objects.filter(regno=new_regno).exists():
        numeric_part += 1
        new_regno = f"P{numeric_part}"
        print(f"Regno {new_regno} already exists, trying next...")
    
    # Update MongoDB with new regno
    db.lastregno.update_one({}, {"$set": {"LAST_PREGNO": new_regno}})
    print(f"Updated participant regno in MongoDB to: {new_regno}")
    return new_regno

def get_next_judge_regno():
    """Generate next judge registration number from MongoDB lastregno collection"""
    # Get current judge regno from MongoDB
    lastregno_doc = db.lastregno.find_one()
    if not lastregno_doc:
        # Initialize if collection doesn't exist
        db.lastregno.insert_one({"LAST_PREGNO": "P1015", "LAST_TREGNO": "T1015", "LAST_JREGNO": "J1015", "LAST_VREGNO": "V1015"})
        lastregno_doc = db.lastregno.find_one()
    
    current_regno = lastregno_doc.get("LAST_JREGNO", "J1015")
    numeric_part = int(current_regno[1:])  # Remove 'J' and convert to int
    numeric_part += 1
    new_regno = f"J{numeric_part}"
    
    # Check if this regno already exists in Django database
    while Judge.objects.filter(regno=new_regno).exists():
        numeric_part += 1
        new_regno = f"J{numeric_part}"
        print(f"Regno {new_regno} already exists, trying next...")
    
    # Update MongoDB with new regno
    db.lastregno.update_one({}, {"$set": {"LAST_JREGNO": new_regno}})
    print(f"Updated judge regno in MongoDB to: {new_regno}")
    return new_regno

def get_next_team_regno():
    """Generate next team registration number from MongoDB lastregno collection"""
    # Get current team regno from MongoDB
    lastregno_doc = db.lastregno.find_one()
    if not lastregno_doc:
        # Initialize if collection doesn't exist
        db.lastregno.insert_one({"LAST_PREGNO": "P1015", "LAST_TREGNO": "T1015", "LAST_JREGNO": "J1015", "LAST_VREGNO": "V1015"})
        lastregno_doc = db.lastregno.find_one()
    
    current_regno = lastregno_doc.get("LAST_TREGNO", "T1015")
    numeric_part = int(current_regno[1:])  # Remove 'T' and convert to int
    numeric_part += 1
    new_regno = f"T{numeric_part}"
    
    # Check if this regno already exists in Django database
    while Team.objects.filter(team_id=new_regno).exists():
        numeric_part += 1
        new_regno = f"T{numeric_part}"
        print(f"Team ID {new_regno} already exists, trying next...")
    
    # Update MongoDB with new regno
    db.lastregno.update_one({}, {"$set": {"LAST_TREGNO": new_regno}})
    print(f"Updated team regno in MongoDB to: {new_regno}")
    return new_regno

def get_next_volunteer_regno():
    """Generate next volunteer registration number from MongoDB lastregno collection"""
    # Get current volunteer regno from MongoDB
    lastregno_doc = db.lastregno.find_one()
    if not lastregno_doc:
        # Initialize if collection doesn't exist
        db.lastregno.insert_one({"LAST_PREGNO": "P1015", "LAST_TREGNO": "T1015", "LAST_JREGNO": "J1015", "LAST_VREGNO": "V1015"})
        lastregno_doc = db.lastregno.find_one()
    
    current_regno = lastregno_doc.get("LAST_VREGNO", "V1015")
    numeric_part = int(current_regno[1:])  # Remove 'V' and convert to int
    numeric_part += 1
    new_regno = f"V{numeric_part}"
    
    # Check if this regno already exists in Django database
    while Volunteer.objects.filter(regno=new_regno).exists():
        numeric_part += 1
        new_regno = f"V{numeric_part}"
        print(f"Regno {new_regno} already exists, trying next...")
    
    # Update MongoDB with new regno
    db.lastregno.update_one({}, {"$set": {"LAST_VREGNO": new_regno}})
    print(f"Updated volunteer regno in MongoDB to: {new_regno}")
    return new_regno


def initialize_lastregno_collection():
    """Initialize or sync the lastregno collection with existing Django records"""
    # Check if lastregno collection exists
    lastregno_doc = db.lastregno.find_one()
    
    if not lastregno_doc:
        # Initialize with default values
        db.lastregno.insert_one({"LAST_PREGNO": "P1015", "LAST_TREGNO": "T1015", "LAST_JREGNO": "J1015", "LAST_VREGNO": "V1015"})
        print("Initialized lastregno collection with default values")
    else:
        # Sync with existing Django records to ensure we don't have conflicts
        print(f"Current lastregno values: {lastregno_doc}")
        
        # Get highest regnos from Django database
        last_participant = Participant.objects.order_by('-regno').first()
        last_team = Team.objects.order_by('-team_id').first()
        last_judge = Judge.objects.order_by('-regno').first()
        last_volunteer = Volunteer.objects.order_by('-regno').first()
        
        # Update MongoDB if Django has higher values
        updates = {}
        if last_participant and last_participant.regno > lastregno_doc.get("LAST_PREGNO", "P1015"):
            updates["LAST_PREGNO"] = last_participant.regno
            print(f"Updated participant regno to: {last_participant.regno}")
        
        if last_team and last_team.team_id > lastregno_doc.get("LAST_TREGNO", "T1015"):
            updates["LAST_TREGNO"] = last_team.team_id
            print(f"Updated team regno to: {last_team.team_id}")
        
        if last_judge and last_judge.regno > lastregno_doc.get("LAST_JREGNO", "J1015"):
            updates["LAST_JREGNO"] = last_judge.regno
            print(f"Updated judge regno to: {last_judge.regno}")
        
        if last_volunteer and last_volunteer.regno > lastregno_doc.get("LAST_VREGNO", "V1015"):
            updates["LAST_VREGNO"] = last_volunteer.regno
            print(f"Updated volunteer regno to: {last_volunteer.regno}")
        
        if updates:
            db.lastregno.update_one({}, {"$set": updates})
            print(f"Synced lastregno collection with Django records: {updates}")

def signup_landing_page(request):
    # Initialize/sync lastregno collection
    initialize_lastregno_collection()
    
    # Test MongoDB connection on landing page
    try:
        test_result = db.participants.find_one()
        print(f"MongoDB test query result: {test_result}")
        
        # Test lastregno collection
        lastregno_doc = db.lastregno.find_one()
        print(f"Last registration numbers: {lastregno_doc}")
    except Exception as e:
        print(f"MongoDB connection test failed: {e}")
    
    return render(request, 'signup_landing_page.html')

def signup_view_for_participant(request):
    if request.method == 'POST':
        participant_form = ParticipantForm(request.POST)

        if participant_form.is_valid():
            try:
                # Create user account
                user = participant_form.save()
                print(f"User created with ID: {user.id}")

                # Generate next participant registration number
                regno = get_next_participant_regno()
                print(f"Generated regno: {regno}")

                # Create participant record in MongoDB
                participant_data = {
                    "user_id": user.id,
                    "regno": regno,
                    "fname": participant_form.cleaned_data['first_name'],
                    "lname": participant_form.cleaned_data['last_name'],
                "college_name": participant_form.cleaned_data['college_name'],
                "department": participant_form.cleaned_data['department'],
                "year": participant_form.cleaned_data['year'],
                "dateofbirth": datetime.combine(participant_form.cleaned_data['dateofbirth'], datetime.min.time()),
                "ename": participant_form.cleaned_data['ename'],
                    "team_id": participant_form.cleaned_data.get('team_id', '')
                }
                
                # Save to MongoDB
                result = db.participants.insert_one(participant_data)
                print(f"Participant inserted to MongoDB with ID: {result.inserted_id}")
                
                # Save to Django model
                django_participant = Participant.objects.create(
                    user=user,
                    regno=regno,
                    fname=participant_form.cleaned_data['first_name'],
                    lname=participant_form.cleaned_data['last_name'],
                    college_name=participant_form.cleaned_data['college_name'],
                    department=participant_form.cleaned_data['department'],
                    year=participant_form.cleaned_data['year'],
                    dateofbirth=datetime.combine(participant_form.cleaned_data['dateofbirth'], datetime.min.time()),
                    ename=participant_form.cleaned_data['ename'],
                    team_id=participant_form.cleaned_data.get('team_id', '')
                )
                print(f"Participant saved to Django with ID: {django_participant.id}")
                print(f"Participant created successfully with regno: {regno}")
                
                return redirect('signup_landing')
            except Exception as e:
                print(f"Error creating participant: {e}")
                return render(request, 'signup_participant_form.html', {
                    'participant_form': participant_form,
                    'error_message': 'Registration failed. Please try again.'
                })
        else:
            print(f"Form validation errors: {participant_form.errors}")
            return render(request, 'signup_participant_form.html', {
                'participant_form': participant_form,
                'error_message': f'Form validation failed: {participant_form.errors}'
            })
    else:
        participant_form = ParticipantForm()
    
    return render(request, 'signup_participant_form.html', {
        'participant_form': participant_form
    })

def signup_view_for_volunteer(request):
    if request.method == 'POST':
        volunteer_form = VolunteerForm(request.POST)

        if volunteer_form.is_valid():
            try:
                # Create user account
                user = volunteer_form.save()
                print(f"User created with ID: {user.id}")

                # Generate next volunteer registration number
                regno = get_next_volunteer_regno()
                print(f"Generated regno: {regno}")

                # Create volunteer record in MongoDB with correct schema (without metadata fields)
                volunteer_data = {
                    "regno": regno,
                    "fname": volunteer_form.cleaned_data['first_name'],
                    "lname": volunteer_form.cleaned_data['last_name'],
                    "department": volunteer_form.cleaned_data['department'],
                    "academic_year": volunteer_form.cleaned_data['academic_year'],
                    "rollno": volunteer_form.cleaned_data['rollno'],
                    "college_name": volunteer_form.cleaned_data['college_name'],
                    "user_id": user.id,
                    # Metadata fields will be set by organisers later
                    "role": "",
                    "assigned_to_team": "",
                    "assigned_to_judge": None  # MongoDB also expects null for integer fields
                }
                
                # Save to MongoDB
                result = db.volunteers.insert_one(volunteer_data)
                print(f"Volunteer inserted to MongoDB with ID: {result.inserted_id}")
                
                # Save to Django model
                django_volunteer = Volunteer.objects.create(
                    user=user,
                    regno=regno,
                    fname=volunteer_form.cleaned_data['first_name'],
                    lname=volunteer_form.cleaned_data['last_name'],
                    department=volunteer_form.cleaned_data['department'],
                    academic_year=volunteer_form.cleaned_data['academic_year'],
                    rollno=volunteer_form.cleaned_data['rollno'],
                    college_name=volunteer_form.cleaned_data['college_name'],
                    # Metadata fields will be set by organisers later
                    role="",
                    assigned_to_team="",
                    assigned_to_judge=None  # IntegerField expects None, not empty string
                )
                print(f"Volunteer saved to Django with ID: {django_volunteer.id}")
                print(f"Volunteer created successfully with regno: {regno}")
                
                return redirect('signup_landing')
            except Exception as e:
                print(f"Error creating volunteer: {e}")
                return render(request, 'signup_volunteer_page.html', {
                    'volunteer_form': volunteer_form,
                    'error_message': 'Registration failed. Please try again.'
                })
        else:
            print(f"Form validation errors: {volunteer_form.errors}")
            return render(request, 'signup_volunteer_page.html', {
                'volunteer_form': volunteer_form,
                'error_message': f'Form validation failed: {volunteer_form.errors}'
            })
    else:
        volunteer_form = VolunteerForm()
    
    return render(request, 'signup_volunteer_page.html', {'volunteer_form': volunteer_form})

def signup_view_for_judge(request):
    if request.method == 'POST':
        judge_form = JudgeForm(request.POST)

        if judge_form.is_valid():
            try:
                # Create user account
                user = judge_form.save()
                print(f"User created with ID: {user.id}")

                # Generate next judge registration number
                regno = get_next_judge_regno()
                print(f"Generated regno: {regno}")

                # Create judge record in MongoDB with correct schema
                judge_data = {
                    "regno": regno,
                    "fname": judge_form.cleaned_data['first_name'],
                    "lname": judge_form.cleaned_data['last_name'],
                    "ename": judge_form.cleaned_data['ename'],
                    "user_id": user.id
                }
                
                # Save to MongoDB
                result = db.judges.insert_one(judge_data)
                print(f"Judge inserted to MongoDB with ID: {result.inserted_id}")
                
                # Save to Django model
                django_judge = Judge.objects.create(
                    user=user,
                    regno=regno,
                    fname=judge_form.cleaned_data['first_name'],
                    lname=judge_form.cleaned_data['last_name'],
                    ename=judge_form.cleaned_data['ename']
                )
                print(f"Judge saved to Django with ID: {django_judge.id}")
                print(f"Judge created successfully with regno: {regno}")
                
                return redirect('signup_landing')
            except Exception as e:
                print(f"Error creating judge: {e}")
                return render(request, 'signup_judge_page.html', {
                    'judge_form': judge_form,
                    'error_message': 'Registration failed. Please try again.'
                })
        else:
            print(f"Form validation errors: {judge_form.errors}")
            return render(request, 'signup_judge_page.html', {
                'judge_form': judge_form,
                'error_message': f'Form validation failed: {judge_form.errors}'
            })
    else:
        judge_form = JudgeForm()
    
    return render(request, 'signup_judge_page.html', {'judge_form': judge_form})

def create_team_view(request):
    if request.method == 'POST':
        event_id = request.POST.get('event_id')
        registration_type = request.POST.get('registration_type')
        
        if event_id:
            # Fetch the selected event
            event = db.events.find_one({"id": int(event_id)})
            if event:
                if registration_type == 'team':
                    # Handle team creation with participant registration
                    participant_form = ParticipantForm(request.POST)
                    
                    if participant_form.is_valid():
                        try:
                            # Create user account
                            user = participant_form.save()
                            print(f"User created with ID: {user.id}")
                            
                            # Generate participant registration number
                            regno = get_next_participant_regno()
                            print(f"Generated participant regno: {regno}")
                            
                            # Generate team registration number
                            team_id = get_next_team_regno()
                            print(f"Generated team_id: {team_id}")
                            
                            # Create participant record with correct schema
                            participant_data = {
                                "regno": regno,
                                "fname": participant_form.cleaned_data['first_name'],
                                "lname": participant_form.cleaned_data['last_name'],
                                "college_name": participant_form.cleaned_data['college_name'],
                                "department": participant_form.cleaned_data['department'],
                                "year": participant_form.cleaned_data['year'],
                                "dateofbirth": datetime.combine(participant_form.cleaned_data['dateofbirth'], datetime.min.time()),
                                "ename": event['ename'],
                                "team_id": team_id,
                                "user_id": user.id
                            }
                            
                            # Save participant to MongoDB
                            try:
                                print(f"Attempting to save participant to MongoDB: {participant_data}")
                                participant_result = db.participants.insert_one(participant_data)
                                print(f"Participant inserted to MongoDB with ID: {participant_result.inserted_id}")
                                
                                # Verify participant insertion
                                verification = db.participants.find_one({"regno": regno})
                                if verification:
                                    print(f"Participant MongoDB verification successful: {verification}")
                                else:
                                    print("Participant MongoDB verification failed - record not found")
                                    
                            except Exception as mongo_error:
                                print(f"Participant MongoDB error: {mongo_error}")
                                raise mongo_error
                            
                            # Create team record with correct schema
                            team_data = {
                                "team_id": team_id,
                                "team_name": request.POST.get('team_name'),
                                "team_lead_participant_regno": regno,
                                "event_id": int(event_id)
                            }
                            
                            # Save team to MongoDB
                            try:
                                print(f"Attempting to save team to MongoDB: {team_data}")
                                team_result = db.teams.insert_one(team_data)
                                print(f"Team inserted to MongoDB with ID: {team_result.inserted_id}")
                                
                                # Verify team insertion
                                team_verification = db.teams.find_one({"team_id": team_id})
                                if team_verification:
                                    print(f"Team MongoDB verification successful: {team_verification}")
                                else:
                                    print("Team MongoDB verification failed - record not found")
                                    
                            except Exception as mongo_error:
                                print(f"Team MongoDB error: {mongo_error}")
                                raise mongo_error
                            
                            # Save participant to Django model
                            django_participant = Participant.objects.create(
                                user=user,
                                regno=regno,
                                fname=participant_form.cleaned_data['first_name'],
                                lname=participant_form.cleaned_data['last_name'],
                                college_name=participant_form.cleaned_data['college_name'],
                                department=participant_form.cleaned_data['department'],
                                year=participant_form.cleaned_data['year'],
                                dateofbirth=datetime.combine(participant_form.cleaned_data['dateofbirth'], datetime.min.time()),
                                ename=event['ename'],
                                team_id=team_id
                            )
                            print(f"Participant saved to Django with ID: {django_participant.id}")
                            
                            # Save team to Django model
                            django_team = Team.objects.create(
                                team_id=team_id,
                                team_name=request.POST.get('team_name'),
                                team_lead_participant_regno=regno,
                                event_id=int(event_id)
                            )
                            print(f"Team saved to Django with ID: {django_team.id}")
                            
                            print(f"Team {team_id} created successfully with team leader {regno}")
                            return redirect('signup_landing')
                            
                        except Exception as e:
                            print(f"Error creating team: {e}")
                            return render(request, 'create_new_team.html', {
                                'selected_event': event,
                                'participant_form': participant_form,
                                'error_message': 'Team creation failed. Please try again.'
                            })
                    else:
                        return render(request, 'create_new_team.html', {
                            'selected_event': event,
                            'participant_form': participant_form
                        })
                else:
                    # Handle individual registration
                    print(f"Processing individual registration for event: {event['ename']}")
                    participant_form = ParticipantForm(request.POST)
                    print(f"Form data: {request.POST}")
                    
                    if participant_form.is_valid():
                        # Create user account
                        user = participant_form.save()
                        print(f"User created with ID: {user.id}")
                        
                        # Generate participant registration number
                        regno = get_next_participant_regno()
                        print(f"Generated regno: {regno}")
                        
                        # Create participant record with correct schema
                        participant_data = {
                            "regno": regno,
                            "fname": participant_form.cleaned_data['first_name'],
                            "lname": participant_form.cleaned_data['last_name'],
                            "college_name": participant_form.cleaned_data['college_name'],
                            "department": participant_form.cleaned_data['department'],
                            "year": participant_form.cleaned_data['year'],
                            "dateofbirth": datetime.combine(participant_form.cleaned_data['dateofbirth'], datetime.min.time()),
                            "ename": event['ename'],
                            "team_id": "",
                            "user_id": user.id
                        }
                        
                        # Save to MongoDB
                        try:
                            # Test MongoDB connection
                            print(f"MongoDB connection test: {db.name}")
                            print(f"Available collections: {db.list_collection_names()}")
                            
                            print(f"Attempting to save to MongoDB: {participant_data}")
                            result = db.participants.insert_one(participant_data)
                            print(f"Participant inserted to MongoDB with ID: {result.inserted_id}")
                            
                            # Verify the insertion
                            verification = db.participants.find_one({"regno": regno})
                            if verification:
                                print(f"MongoDB verification successful: {verification}")
                            else:
                                print("MongoDB verification failed - record not found")
                                
                        except Exception as mongo_error:
                            print(f"MongoDB error: {mongo_error}")
                            print(f"MongoDB error type: {type(mongo_error)}")
                            return render(request, 'individual_participant_registration.html', {
                                'selected_event': event,
                                'participant_form': participant_form,
                                'error_message': f'MongoDB error: {str(mongo_error)}'
                            })
                        
                        # Save to Django model
                        try:
                            django_participant = Participant.objects.create(
                                user=user,
                                regno=regno,
                                fname=participant_form.cleaned_data['first_name'],
                                lname=participant_form.cleaned_data['last_name'],
                                college_name=participant_form.cleaned_data['college_name'],
                                department=participant_form.cleaned_data['department'],
                                year=participant_form.cleaned_data['year'],
                                dateofbirth=datetime.combine(participant_form.cleaned_data['dateofbirth'], datetime.min.time()),
                                ename=event['ename'],
                                team_id=""
                            )
                            print(f"Participant saved to Django with ID: {django_participant.id}")
                        except Exception as django_error:
                            print(f"Django error: {django_error}")
                            return render(request, 'individual_participant_registration.html', {
                                'selected_event': event,
                                'participant_form': participant_form,
                                'error_message': f'Django error: {str(django_error)}'
                            })
                        
                        print(f"Individual participant {regno} created successfully")
                        return redirect('signup_landing')
                    else:
                        print(f"Form validation errors: {participant_form.errors}")
                        return render(request, 'individual_participant_registration.html', {
                            'selected_event': event,
                            'participant_form': participant_form,
                            'error_message': f'Form validation failed: {participant_form.errors}'
                        })
    else:
        # GET request - show form
        event_id = request.GET.get('event_id')
        registration_type = request.GET.get('registration_type')
        
        if event_id:
            event = db.events.find_one({"id": int(event_id)})
            if event:
                participant_form = ParticipantForm()
                if registration_type == 'individual':
                    # For individual registration, show the generic signup form
                    print(f"Loading individual registration form for event: {event['ename']}")
                    return render(request, 'individual_participant_registration.html', {
                        'selected_event': event,
                        'participant_form': participant_form
                    })
                else:
                    # For team registration, show team creation form
                    return render(request, 'create_new_team.html', {
                        'selected_event': event,
                        'participant_form': participant_form
                    })
    
    return redirect('signup_participant_page')

def join_team_view(request):
    if request.method == 'POST':
        event_id = request.POST.get('event_id')
        team_id = request.POST.get('team_id')
        
        if event_id and team_id:
            # Fetch the selected event and team
            event = db.events.find_one({"id": int(event_id)})
            team = db.teams.find_one({"team_id": team_id, "event_id": int(event_id)})
            
            if event and team:
                # Show participant registration form for joining team
                participant_form = ParticipantForm()
                return render(request, 'join_team_registration.html', {
                    'selected_event': event,
                    'selected_team': team,
                    'participant_form': participant_form
                })
            else:
                return render(request, 'join_team.html', {
                    'selected_event': event,
                    'error_message': 'Team not found. Please select a valid team.'
                })
    else:
        # GET request - show team selection
        event_id = request.GET.get('event_id')
        if event_id:
            event = db.events.find_one({"id": int(event_id)})
            if event:
                teams = list(db.teams.find({"event_id": int(event_id)}, {"team_id": 1, "team_name": 1, "current_members": 1, "max_members": 1}))
                return render(request, 'join_team.html', {
                    'selected_event': event,
                    'available_teams': teams
                })
    
    return redirect('signup_participant_page')

def join_team_registration_view(request):
    """Handle participant registration when joining an existing team"""
    if request.method == 'POST':
        event_id = request.POST.get('event_id')
        team_id = request.POST.get('team_id')
        
        participant_form = ParticipantForm(request.POST)
        
        if participant_form.is_valid():
            try:
                # Create user account
                user = participant_form.save()
                print(f"User created with ID: {user.id}")
                
                # Generate participant registration number
                regno = get_next_participant_regno()
                print(f"Generated regno: {regno}")
                
                # Fetch event details
                event = db.events.find_one({"id": int(event_id)})
                
                # Create participant record with correct schema
                participant_data = {
                    "regno": regno,
                    "fname": participant_form.cleaned_data['first_name'],
                    "lname": participant_form.cleaned_data['last_name'],
                    "college_name": participant_form.cleaned_data['college_name'],
                    "department": participant_form.cleaned_data['department'],
                    "year": participant_form.cleaned_data['year'],
                    "dateofbirth": datetime.combine(participant_form.cleaned_data['dateofbirth'], datetime.min.time()),
                    "ename": event['ename'],
                    "team_id": team_id,
                    "user_id": user.id
                }
                
                # Save participant to MongoDB
                try:
                    print(f"Attempting to save participant to MongoDB: {participant_data}")
                    participant_result = db.participants.insert_one(participant_data)
                    print(f"Participant inserted to MongoDB with ID: {participant_result.inserted_id}")
                    
                    # Verify participant insertion
                    verification = db.participants.find_one({"regno": regno})
                    if verification:
                        print(f"Participant MongoDB verification successful: {verification}")
                    else:
                        print("Participant MongoDB verification failed - record not found")
                        
                except Exception as mongo_error:
                    print(f"Participant MongoDB error: {mongo_error}")
                    raise mongo_error
                
                # Save participant to Django model
                django_participant = Participant.objects.create(
                    user=user,
                    regno=regno,
                    fname=participant_form.cleaned_data['first_name'],
                    lname=participant_form.cleaned_data['last_name'],
                    college_name=participant_form.cleaned_data['college_name'],
                    department=participant_form.cleaned_data['department'],
                    year=participant_form.cleaned_data['year'],
                    dateofbirth=datetime.combine(participant_form.cleaned_data['dateofbirth'], datetime.min.time()),
                    ename=event['ename'],
                    team_id=team_id
                )
                print(f"Participant saved to Django with ID: {django_participant.id}")
                
                print(f"Participant {regno} successfully joined team {team_id}")
                return redirect('signup_landing')
                
            except Exception as e:
                print(f"Error joining team: {e}")
                # Re-fetch event and team for error display
                event = db.events.find_one({"id": int(event_id)})
                team = db.teams.find_one({"team_id": team_id})
                return render(request, 'join_team_registration.html', {
                    'selected_event': event,
                    'selected_team': team,
                    'participant_form': participant_form,
                    'error_message': 'Failed to join team. Please try again.'
                })
        else:
            print(f"Form validation errors: {participant_form.errors}")
            # Re-fetch event and team for error display
            event = db.events.find_one({"id": int(event_id)})
            team = db.teams.find_one({"team_id": team_id})
            return render(request, 'join_team_registration.html', {
                'selected_event': event,
                'selected_team': team,
                'participant_form': participant_form
            })
    
    return redirect('signup_participant_page')

def signup_participant_page_view(request):
    """Display the participant signup page with event selection"""
    # Fetch actual events from MongoDB
    events = list(db.events.find({}, {"id": 1, "ename": 1, "edescription": 1, "startdate": 1, "enddate": 1, "status": 1}))
    return render(request, 'signup_participant_page.html', {'events': events})

def registration_type_selection_view(request):
    """Handle registration type selection after event selection"""
    if request.method == 'POST':
        event_id = request.POST.get('event_id')
        if event_id:
            # Fetch the selected event
            event = db.events.find_one({"id": int(event_id)})
            if event:
                return render(request, 'registration_type_selection.html', {'selected_event': event})
    
    return redirect('signup_participant_page')

def team_selection_view(request):
    """Handle team selection after registration type selection"""
    if request.method == 'POST':
        event_id = request.POST.get('event_id')
        registration_type = request.POST.get('registration_type')
        
        if event_id:
            # Fetch the selected event
            event = db.events.find_one({"id": int(event_id)})
            if event:
                if registration_type == 'team':
                    # Fetch available teams for this event
                    teams = list(db.teams.find({"event_id": int(event_id)}, {"team_id": 1, "team_name": 1}))
                    return render(request, 'team_selection.html', {
                        'selected_event': event,
                        'registration_type': registration_type,
                        'available_teams': teams
                    })
                else:
                    # Individual registration - redirect to individual form
                    return redirect(f'/create_team/?event_id={event_id}&registration_type=individual')
    else:
        # GET request - handle back navigation
        event_id = request.GET.get('event_id')
        registration_type = request.GET.get('registration_type')
        
        if event_id:
            event = db.events.find_one({"id": int(event_id)})
            if event:
                if registration_type == 'team':
                    # Fetch available teams for this event
                    teams = list(db.teams.find({"event_id": int(event_id)}, {"team_id": 1, "team_name": 1}))
                    return render(request, 'team_selection.html', {
                        'selected_event': event,
                        'registration_type': registration_type,
                        'available_teams': teams
                    })
                else:
                    # Individual registration - redirect to individual form
                    return redirect(f'/create_team/?event_id={event_id}&registration_type=individual')
    
    return redirect('signup_participant_page')

def login_view(request):
    return render(request, 'login_landing_page.html')

def volunteer_login_view(request):
    if request.method == 'POST':
        lname = request.POST.get('lname')
        regno = request.POST.get('regno')
        password = request.POST.get('password')
        
        if lname and regno and password:
            # Find volunteer in Django database
            try:
                volunteer = Volunteer.objects.get(regno=regno, lname=lname)
                # Check password using Django's user authentication
                if volunteer.user.check_password(password):
                    login(request, volunteer.user)
                    print(f"Volunteer {regno} logged in successfully")
                    return redirect('volunteer_home_page')
                else:
                    return render(request, 'login_volunteer_page.html', {
                        'error_message': 'Invalid password'
                    })
            except Volunteer.DoesNotExist:
                return render(request, 'login_volunteer_page.html', {
                    'error_message': 'Invalid registration number or last name'
                })
        else:
            return render(request, 'login_volunteer_page.html', {
                'error_message': 'Please fill in all fields'
            })
    
    return render(request, 'login_volunteer_page.html')

def organiser_login_view(request):
    if request.method == 'POST':
        lname = request.POST.get('lname')
        regno = request.POST.get('regno')
        password = request.POST.get('password')
        
        if lname and regno and password:
            # Find organiser in MongoDB database
            organiser = db.organisers.find_one({
                "lname": lname,
                "regno": regno,
                "password": password
            })
            
            if organiser:
                # Store organiser info in session for MongoDB-based authentication
                request.session['organiser_id'] = organiser['id']
                request.session['organiser_regno'] = organiser['regno']
                request.session['organiser_fname'] = organiser['fname']
                request.session['organiser_lname'] = organiser['lname']
                request.session['organiser_designation'] = organiser['designation']
                request.session['organiser_college'] = organiser['college_name']
                request.session['organiser_department'] = organiser['department']
                request.session['is_organiser'] = True
                
                print(f"Organiser {regno} logged in successfully via MongoDB")
                return redirect('organiser_home_page')
            else:
                return render(request, 'organiser_login.html', {
                    'error_message': 'Invalid credentials'
                })
    else:
            return render(request, 'organiser_login.html', {
                'error_message': 'Please fill in all fields'
            })
    
    return render(request, 'organiser_login.html')

def authority_login_view(request):
    if request.method == 'POST':
        lname = request.POST.get('lname')
        regno = request.POST.get('regno')
        password = request.POST.get('password')
        
        if lname and regno and password:
            # Find authority in MongoDB database
            authority = db.authority.find_one({
                "lname": lname,
                "regno": regno,
                "password": password
            })
            
            if authority:
                # Store authority info in session for MongoDB-based authentication
                request.session['authority_id'] = str(authority['_id'])  # Convert ObjectId to string
                request.session['authority_regno'] = authority['regno']
                request.session['authority_fname'] = authority['fname']
                request.session['authority_lname'] = authority['lname']
                request.session['authority_designation'] = authority['designation']
                request.session['authority_college'] = authority['college_name']
                request.session['authority_department'] = authority['department']
                request.session['is_authority'] = True
                
                print(f"Authority {regno} logged in successfully via MongoDB")
                return redirect('authority_home_page')
            else:
                return render(request, 'authority_login.html', {
                    'error_message': 'Invalid credentials'
                })
        else:
            return render(request, 'authority_login.html', {
                'error_message': 'Please fill in all fields'
            })
    
    return render(request, 'authority_login.html')

def logout_view(request):
    logout(request)
    return redirect('login_view')
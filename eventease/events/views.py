from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from userlogin.models import Volunteer
from pymongo import MongoClient
import datetime

# -------------------------
# MongoDB Connection Setup
# -------------------------
try:
    client = MongoClient(
        "mongodb+srv://neerajKharde:NGTPK6494Q@cluster0.hvivdfy.mongodb.net/EventEase?retryWrites=true&w=majority&appName=Cluster0"
    )
    db = client["EventEase"]
    client.admin.command("ping")
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")
    db = None

# -------------------------
# Cleanup Functions
# -------------------------
def cleanup_temporary_data(event_id, event_name):
    """Clean up all temporary data after successful review request creation"""
    if not db:
        return
    
    try:
        # 1. Clean up judge mappings
        db.judge_teams.delete_many({'event_id': event_id})
        db.judge_participant.delete_many({'event_id': event_id})
        
        # 2. Clean up volunteer mappings
        db.volunteers.update_many(
            {'assigned_to_judge': {'$exists': True}},
            {'$unset': {'assigned_to_judge': ''}}
        )
        db.volunteers.update_many(
            {'assigned_to_team': {'$exists': True}},
            {'$unset': {'assigned_to_team': ''}}
        )
        
        # 3. Clean up equipment mappings
        db.event_equipment.delete_many({'event_id': event_id})
        
        # 4. Clean up managed performances
        db.performances.delete_many({'event_id': event_id})
        
        # 5. Clean up sponsor mappings and budget allocations
        db.event_budgets.delete_many({'ename': event_id})
        
        print(f"✅ Cleaned up temporary data for event {event_id} ({event_name})")
        
    except Exception as e:
        print(f"❌ Error cleaning up temporary data: {e}")

# -------------------------
# Organiser Dashboard
# -------------------------
def organiser_home_page(request):
    """Display the organiser dashboard"""
    if not request.session.get("is_organiser", False):
        return redirect("organiser_login")
    
    organiser_info = {
        "fname": request.session.get("organiser_fname", ""),
        "lname": request.session.get("organiser_lname", ""),
        "regno": request.session.get("organiser_regno", ""),
        "designation": request.session.get("organiser_designation", ""),
        "college": request.session.get("organiser_college", ""),
        "department": request.session.get("organiser_department", ""),
    }

    # Initialize empty lists
    venues, volunteers, judges, teams, events, sponsors, sponsor_tiers, participants, equipment = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )

    if db:
        try:
            venues = list(db.venues.find())
            volunteers = list(db.volunteers.find())
            judges = list(db.judges.find())
            teams = list(db.teams.find())
            events = list(db.events.find())
            sponsors = list(db.sponsors.find())
            sponsor_tiers = list(db.sponsor_tiers.find())
            participants = list(db.participants.find())
            equipment = list(db.equipment.find())

        except Exception as e:
            messages.warning(request, f"Could not fetch data: {e}")
    else:
        messages.error(request, "MongoDB connection unavailable.")

    # Handle POST deletions
    if request.method == "POST":
        action = request.POST.get("action")
        try:
            if action == "delete_judge_team":
                judge_id = int(request.POST.get("judge_id"))
                team_id = request.POST.get("team_id")
                result = db.judge_teamss.delete_one({"judge_id": judge_id, "team_id": team_id})
                messages.success(request, "Judge-Team assignment removed" if result.deleted_count else "Assignment not found")

            elif action == "delete_judge_participant":
                participant_id = int(request.POST.get("participant_id"))
                result = db.participants.update_one(
                    {"id": participant_id}, {"$unset": {"assigned_judge": ""}}
                )
                messages.success(
                    request,
                    "Judge assignment removed" if result.modified_count else "Participant not found or unchanged",
                )

            elif action == "delete_performance":
                performance_id = int(request.POST.get("performance_id"))
                result = db.performances.delete_one({"id": performance_id})
                messages.success(
                    request,
                    "Performance deleted" if result.deleted_count else "Performance not found",
                )

        except Exception as e:
            messages.error(request, f"Action failed: {e}")

    # Fetch all assignments
    judge_team_assignments, judge_participant_assignments, performances = [], [], []

    if db:
        try:
            # Judge-Team Assignments
            for assignment in db.judge_teams.find():
                judge = db.judges.find_one({"id": assignment.get("judge_id")})
                team = db.teams.find_one({"team_id": assignment.get("team_id")})
                if judge and team:
                    judge_team_assignments.append({"judge": judge, "team": team})

            # Judge-Participant Assignments
            for participant in db.participants.find({"assigned_judge": {"$exists": True, "$ne": None}}):
                judge = db.judges.find_one({"id": participant.get("assigned_judge")})
                if judge:
                    judge_participant_assignments.append({"judge": judge, "participant": participant})

            # Performances
            for performance in db.performances.find():
                # Get participant details - try both integer and ObjectId queries
                participant = None
                participant_id = performance.get('participant_id')
                if isinstance(participant_id, int):
                    participant = db.participants.find_one({'id': participant_id})
                else:
                    # Try MongoDB _id field
                    participant = db.participants.find_one({'_id': participant_id})
                
                # Get equipment details - try both integer and ObjectId queries
                equipment_item = None
                equipment_id = performance.get('equipment_id')
                if isinstance(equipment_id, int):
                    equipment_item = db.equipment.find_one({'id': equipment_id})
                else:
                    # Try MongoDB _id field
                    equipment_item = db.equipment.find_one({'_id': equipment_id})
                
                if participant and equipment_item:
                    p_copy = performance.copy()
                    p_copy["participant"] = participant
                    p_copy["equipment"] = equipment_item
                    # Ensure performance has an 'id' field (use custom id or MongoDB _id)
                    if 'id' not in p_copy or p_copy['id'] is None:
                        p_copy['id'] = str(p_copy.get('_id', ''))
                    performances.append(p_copy)
            
        except Exception as e:
            messages.warning(request, f"Assignment fetch error: {e}")
    
    # Fetch plan requests with all statuses
    plan_requests = []
    approved_event_ids = set()  # Track events that have approved requests
    if db:
        try:
            plan_requests_raw = list(db.plan_requests_by_organiser.find())
            # Convert ObjectId to string for template compatibility
            plan_requests = []
            for req in plan_requests_raw:
                req['request_id'] = str(req['_id'])  # Add string version of ObjectId
                plan_requests.append(req)
                
                # Track approved events
                if req.get('status') == 'APPROVED' and req.get('event', {}).get('id'):
                    approved_event_ids.add(req['event']['id'])
        except Exception as e:
            messages.warning(request, f"Could not fetch plan requests: {e}")

    context = {
        "organiser": organiser_info,
        "venues": venues,
        "volunteers": volunteers,
        "judges": judges,
        "teams": teams,
        "events": events,
        "sponsors": sponsors,
        "sponsor_tiers": sponsor_tiers,
        "participants": participants,
        "equipment": equipment,
        "judge_team_assignments": judge_team_assignments,
        "judge_participant_assignments": judge_participant_assignments,
        "performances": performances,
        "plan_requests": plan_requests,
        "approved_event_ids": approved_event_ids,
    }

    return render(request, "events/organiser_home_page.html", context)


# -------------------------
# Assign Judge to Team
# -------------------------
def assign_judge_to_team(request):
    if not request.session.get("is_organiser", False):
        return redirect("organiser_login")

    if request.method == "POST":
        try:
            judge_id = int(request.POST.get("judge_id"))
            team_id = request.POST.get("team_id")

            # Validation: Check if team already has a judge assigned
            existing_team_judge = db.judge_teams.find_one({'team_id': team_id})
            if existing_team_judge:
                existing_judge_id = existing_team_judge.get('judge_id')
                # Get judge details for error message
                existing_judge = db.judges.find_one({'id': existing_judge_id}) or db.judges.find_one({'_id': existing_judge_id})
                judge_name = f"{existing_judge.get('fname', '')} {existing_judge.get('lname', '')}" if existing_judge else f"Judge {existing_judge_id}"
                messages.error(request, f'Team {team_id} is already assigned to {judge_name}. Each team can only have one judge.')
                return redirect("organiser_home_page")

            db.judge_teams.insert_one({"judge_id": judge_id, "team_id": team_id})
            messages.success(request, f"Judge {judge_id} assigned to team {team_id}")

        except Exception as e:
            messages.error(request, f"Error assigning judge to team: {e}")

    return redirect("organiser_home_page")


# -------------------------
# Assign Judge to Participant
# -------------------------
def assign_judge_to_participant(request):
    if not request.session.get("is_organiser", False):
        return redirect("organiser_login")

    if request.method == "POST":
        try:
            judge_id = int(request.POST.get("judge_id"))
            participant_id = int(request.POST.get("participant_id"))

            # Validation: Check if participant already has a judge assigned
            existing_participant_judge = db.judge_participant.find_one({'participant_id': participant_id})
            if existing_participant_judge:
                existing_judge_id = existing_participant_judge.get('judge_id')
                # Get judge details for error message
                existing_judge = db.judges.find_one({'id': existing_judge_id}) or db.judges.find_one({'_id': existing_judge_id})
                judge_name = f"{existing_judge.get('fname', '')} {existing_judge.get('lname', '')}" if existing_judge else f"Judge {existing_judge_id}"
                messages.error(request, f'Participant {participant_id} is already assigned to {judge_name}. Each participant can only have one judge.')
                return redirect("organiser_home_page")

            result = db.participants.update_one(
                {"id": participant_id}, {"$set": {"assigned_judge": judge_id}}
            )

            if result.modified_count:
                messages.success(request, f"Judge {judge_id} assigned to participant {participant_id}")
            else:
                messages.warning(request, "No participant updated")

        except Exception as e:
            messages.error(request, f"Error assigning judge: {e}")

    return redirect("organiser_home_page")


def organiser_logout(request):
    """Logout organiser and clear session"""
    # Clear organiser session data
    request.session.pop('organiser_id', None)
    request.session.pop('organiser_regno', None)
    request.session.pop('organiser_fname', None)
    request.session.pop('organiser_lname', None)
    request.session.pop('organiser_designation', None)
    request.session.pop('organiser_college', None)
    request.session.pop('organiser_department', None)
    request.session.pop('is_organiser', None)
    
    return redirect('login_view')

def authority_home_page(request):
    """Display the authority dashboard"""
    # Check if user is authenticated as authority via MongoDB session
    if not request.session.get('is_authority', False):
        return redirect('authority_login')
    
    # Get authority info from session
    authority_info = {
        'fname': request.session.get('authority_fname', ''),
        'lname': request.session.get('authority_lname', ''),
        'regno': request.session.get('authority_regno', ''),
        'designation': request.session.get('authority_designation', ''),
        'college': request.session.get('authority_college', ''),
        'department': request.session.get('authority_department', ''),
    }
    
    # Fetch plan requests with REVIEW status
    plan_requests = []
    if db:
        try:
            plan_requests_raw = list(db.plan_requests_by_organiser.find({'status': 'REVIEW'}))
            # Convert ObjectId to string for template compatibility
            plan_requests = []
            for req in plan_requests_raw:
                req['request_id'] = str(req['_id'])  # Add string version of ObjectId
                plan_requests.append(req)
        except Exception as e:
            messages.warning(request, f"Could not fetch plan requests: {e}")
    
    context = {
        'authority': authority_info,
        'plan_requests': plan_requests,
    }
    
    return render(request, 'events/authority_home_page.html', context)

def authority_logout(request):
    """Logout authority and clear session"""
    # Clear authority session data
    request.session.pop('authority_id', None)
    request.session.pop('authority_regno', None)
    request.session.pop('authority_fname', None)
    request.session.pop('authority_lname', None)
    request.session.pop('authority_designation', None)
    request.session.pop('authority_college', None)
    request.session.pop('authority_department', None)
    request.session.pop('is_authority', None)
    
    return redirect('login_view')

@login_required
def volunteer_home_page(request):
    """Display the volunteer dashboard"""
    # Get volunteer info from Django database
    try:
        volunteer = Volunteer.objects.get(user=request.user)
        volunteer_info = {
            'fname': volunteer.fname,
            'lname': volunteer.lname,
            'regno': volunteer.regno,
            'department': volunteer.department,
            'academic_year': volunteer.academic_year,
            'rollno': volunteer.rollno,
            'college_name': volunteer.college_name,
            'role': volunteer.role,
            'assigned_to_team': volunteer.assigned_to_team,
            'assigned_to_judge': volunteer.assigned_to_judge,
        }
        
        # Initialize variables for assigned data
        assigned_team = None
        assigned_judge = None
        assigned_event = None
        team_participants = []
        team_performances = []
        
        # Fetch data from MongoDB if connection is available
        if db:
            try:
                # Fetch team information if volunteer is assigned to a team
                if volunteer.assigned_to_team:
                    assigned_team = db.teams.find_one({'team_id': volunteer.assigned_to_team})
                    if assigned_team:
                        # Fetch event information for this team
                        event_id = assigned_team.get('event_id')
                        if event_id:
                            assigned_event = db.events.find_one({'id': event_id})
                        
                        # Fetch participants in this team
                        team_participants = list(db.participants.find({'team_id': volunteer.assigned_to_team}))
                        
                        # Fetch performances related to this team's participants
                        for participant in team_participants:
                            participant_id = participant.get('id')
                            if participant_id:
                                # Get performances for this participant
                                participant_performances = list(db.performances.find({'participant': participant_id}))
                                team_performances.extend(participant_performances)
                
                # Fetch judge information if volunteer is assigned to a judge
                if volunteer.assigned_to_judge:
                    judge_id = volunteer.assigned_to_judge
                    # Try both integer id and MongoDB _id
                    assigned_judge = db.judges.find_one({'id': judge_id})
                    if not assigned_judge:
                        assigned_judge = db.judges.find_one({'_id': judge_id})
                    
                    # If we don't have event from team assignment, get it from judge
                    if assigned_judge and not assigned_event:
                        event_name = assigned_judge.get('ename')
                        if event_name:
                            assigned_event = db.events.find_one({'ename': event_name})
            
            except Exception as e:
                messages.warning(request, f"Could not fetch assigned data: {e}")
        
        context = {
            'volunteer': volunteer_info,
            'assigned_team': assigned_team,
            'assigned_judge': assigned_judge,
            'assigned_event': assigned_event,
            'team_participants': team_participants,
            'team_performances': team_performances,
        }
        
        return render(request, 'events/volunteer_home_page.html', context)
    except Volunteer.DoesNotExist:
        # If volunteer record doesn't exist, redirect to login
        return redirect('volunteer_login')

# ==================== ORGANISER MANAGEMENT VIEWS ====================

def create_event(request):
    """Create a new event"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            # Get form data
            ename = request.POST.get('ename')
            edescription = request.POST.get('edescription', '')
            startdate_str = request.POST.get('startdate')
            enddate_str = request.POST.get('enddate')
            venue_id = int(request.POST.get('venue_id'))
            status = request.POST.get('status', 'planning')
            
            # Convert datetime strings to datetime objects
            startdate = datetime.datetime.fromisoformat(startdate_str.replace('T', ' '))
            enddate = datetime.datetime.fromisoformat(enddate_str.replace('T', ' '))
            
            # Get next event ID
            last_event = db.events.find().sort('id', -1).limit(1)
            next_id = 1
            if last_event.count() > 0:
                next_id = last_event[0]['id'] + 1
            
            # Create event document
            event_doc = {
                'id': next_id,
                'ename': ename,
                'edescription': edescription,
                'startdate': startdate,
                'enddate': enddate,
                'status': status,
                'venue_id': venue_id
            }
            
            # Insert into MongoDB
            db.events.insert_one(event_doc)
            
            messages.success(request, f'Event "{ename}" created successfully!')
            return redirect('organiser_home_page')
            
        except Exception as e:
            messages.error(request, f'Error creating event: {str(e)}')
            return redirect('organiser_home_page')
    
    return redirect('organiser_home_page')

def create_venue(request):
    """Create a new venue"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            # Get form data
            address = request.POST.get('address')
            capacity = int(request.POST.get('capacity'))
            availability = request.POST.get('availability') == 'true'
            
            # Get next venue ID
            last_venue = db.venues.find().sort('id', -1).limit(1)
            next_id = 1
            if last_venue.count() > 0:
                next_id = last_venue[0]['id'] + 1
            
            # Create venue document
            venue_doc = {
                'id': next_id,
                'address': address,
                'capacity': capacity,
                'availability': availability
            }
            
            # Insert into MongoDB
            db.venues.insert_one(venue_doc)
            
            messages.success(request, f'Venue "{address}" created successfully!')
            return redirect('organiser_home_page')
            
        except Exception as e:
            messages.error(request, f'Error creating venue: {str(e)}')
            return redirect('organiser_home_page')
    
    return redirect('organiser_home_page')

def assign_judge_to_volunteer(request):
    """Assign a judge to a volunteer"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            volunteer_regno = request.POST.get('volunteer_regno')
            judge_regno = request.POST.get('judge_regno')
            
            # Update volunteer with assigned judge
            result = db.volunteers.update_one(
                {'regno': volunteer_regno},
                {'$set': {'assigned_to_judge': judge_regno}}
            )
            
            if result.modified_count > 0:
                messages.success(request, f'Judge {judge_regno} assigned to volunteer {volunteer_regno}')
            else:
                messages.error(request, 'Volunteer not found or no changes made')
                
        except Exception as e:
            messages.error(request, f'Error assigning judge: {str(e)}')
    
    return redirect('organiser_home_page')

def assign_volunteer_tasks(request):
    """Assign tasks to a volunteer"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            volunteer_regno = request.POST.get('volunteer_regno')
            task_description = request.POST.get('task_description', '')
            assigned_to_team = request.POST.get('assigned_to_team', '')
            
            # Update volunteer with task assignment
            update_data = {}
            if task_description:
                update_data['role'] = task_description
            if assigned_to_team:
                update_data['assigned_to_team'] = assigned_to_team
            
            if update_data:
                result = db.volunteers.update_one(
                    {'regno': volunteer_regno},
                    {'$set': update_data}
                )
                
                if result.modified_count > 0:
                    messages.success(request, f'Tasks assigned to volunteer {volunteer_regno}')
                else:
                    messages.error(request, 'Volunteer not found or no changes made')
            
        except Exception as e:
            messages.error(request, f'Error assigning tasks: {str(e)}')
    
    return redirect('organiser_home_page')

def allocate_event_budget(request):
    """Allocate budget for an event"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            event_id = int(request.POST.get('event_id'))
            allotted_amount = float(request.POST.get('allotted_amount'))
            sponsor_id = int(request.POST.get('sponsor_id'))
            organiser_id = request.session.get('organiser_id')
            
            # Get next budget ID
            last_budget = db.event_budgets.find().sort('id', -1).limit(1)
            next_id = 1
            if last_budget.count() > 0:
                next_id = last_budget[0]['id'] + 1
            
            # Create budget document
            budget_doc = {
                'id': next_id,
                'allotted_amount': allotted_amount,
                'organiser': organiser_id,
                'ename': event_id,
                'sponsor': sponsor_id
            }
            
            # Insert into MongoDB
            db.event_budgets.insert_one(budget_doc)
            
            messages.success(request, f'Budget of ₹{allotted_amount} allocated to event {event_id}')
            return redirect('organiser_home_page')
            
        except Exception as e:
            messages.error(request, f'Error allocating budget: {str(e)}')
    
    return redirect('organiser_home_page')

def create_review_request(request):
    """Create a review request for an event"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            event_id = int(request.POST.get('event_id'))
            review_notes = request.POST.get('review_notes', '')
            
            # Check if this event already has an approved request
            existing_approved_request = db.plan_requests_by_organiser.find_one({
                'event.id': event_id,
                'status': 'APPROVED'
            })
            
            if existing_approved_request:
                messages.error(request, f'Cannot create review request: Event "{existing_approved_request["event"]["ename"]}" has already been approved and cannot be reviewed again.')
                return redirect('organiser_home_page')
            
            # Check if this event already has a pending review request
            existing_pending_request = db.plan_requests_by_organiser.find_one({
                'event.id': event_id,
                'status': 'REVIEW'
            })
            
            if existing_pending_request:
                messages.warning(request, f'Event "{existing_pending_request["event"]["ename"]}" already has a pending review request. Please wait for authority approval.')
                return redirect('organiser_home_page')
            
            # Store the selected event in session for the next page
            request.session['selected_event_id'] = event_id
            request.session['review_notes'] = review_notes
            
            return redirect('send_request_to_authority')
            
        except Exception as e:
            messages.error(request, f'Error creating review request: {str(e)}')
    
    return redirect('organiser_home_page')

def send_request_to_authority(request):
    """Display the event planning dashboard for selected event"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    # Get selected event from session
    selected_event_id = request.session.get('selected_event_id')
    if not selected_event_id:
        messages.error(request, 'No event selected. Please create a review request first.')
        return redirect('organiser_home_page')
    
    try:
        # Get the selected event
        selected_event = db.events.find_one({'id': selected_event_id})
        if not selected_event:
            messages.error(request, 'Selected event not found.')
            return redirect('organiser_home_page')
        
        # Handle POST requests for volunteer assignments
        if request.method == 'POST':
            # Check if it's volunteer to judge assignment
            if 'volunteer_regno' in request.POST and 'judge_regno' in request.POST:
                volunteer_regno = request.POST.get('volunteer_regno')
                judge_regno = request.POST.get('judge_regno')
                
                # Update volunteer with assigned judge
                result = db.volunteers.update_one(
                    {'regno': volunteer_regno},
                    {'$set': {'assigned_to_judge': judge_regno}}
                )
                
                if result.modified_count > 0:
                    messages.success(request, f'Volunteer {volunteer_regno} assigned to judge {judge_regno}')
                else:
                    messages.error(request, 'Volunteer not found or no changes made')
            
            # Check if it's volunteer to team assignment
            elif 'volunteer_regno' in request.POST and 'assigned_to_team' in request.POST:
                volunteer_regno = request.POST.get('volunteer_regno')
                team_id = request.POST.get('assigned_to_team')
                
                # Update volunteer with assigned team
                result = db.volunteers.update_one(
                    {'regno': volunteer_regno},
                    {'$set': {'assigned_to_team': team_id}}
                )
                
                if result.modified_count > 0:
                    messages.success(request, f'Volunteer {volunteer_regno} assigned to team {team_id}')
                else:
                    messages.error(request, 'Volunteer not found or no changes made')
            
            
            # Check if it's authority confirmation request
            elif 'confirmation_notes' in request.POST:
                confirmation_notes = request.POST.get('confirmation_notes', '')
                
                # Comprehensive validation before allowing confirmation request
                validation_errors = []
                
                # 1. Check if volunteers are managed (at least one)
                managed_volunteers_count = 0
                for volunteer in db.volunteers.find():
                    if volunteer.get('assigned_to_judge') or volunteer.get('assigned_to_team'):
                        managed_volunteers_count += 1
                
                if managed_volunteers_count == 0:
                    validation_errors.append("At least one volunteer must be assigned to a judge or team")
                
                # 2. Check if event budget is allocated
                budget_allocations_count = db.event_budgets.count_documents({'ename': selected_event_id})
                if budget_allocations_count == 0:
                    validation_errors.append("Event budget must be allocated")
                
                # 3. Check if equipment is assigned
                equipment_assignments_count = db.event_equipment.count_documents({'event_id': selected_event_id})
                if equipment_assignments_count == 0:
                    validation_errors.append("Equipment must be assigned to the event")
                
                # 4. Check if judges are assigned to all teams
                teams_for_event = list(db.teams.find({'event_id': selected_event_id}))
                judge_team_assignments = list(db.judge_teams.find())
                
                for team in teams_for_event:
                    team_has_judge = False
                    for assignment in judge_team_assignments:
                        if assignment.get('team_id') == team.get('team_id'):
                            team_has_judge = True
                            break
                    if not team_has_judge:
                        validation_errors.append(f"Team '{team.get('team_name')}' must have a judge assigned")
                
                # 5. Check if judges are assigned to all participants
                participants_for_event = list(db.participants.find({'ename': selected_event['ename']}))
                judge_participant_assignments = list(db.judge_participant.find({'event_id': selected_event_id}))
                
                for participant in participants_for_event:
                    participant_has_judge = False
                    for assignment in judge_participant_assignments:

                        
                        # Fix ID comparison: handle both ObjectId and integer IDs
                        pid = participant.get('id') or participant.get('_id')
                        aid = assignment.get('participant_id')
                        if str(aid) == str(pid):
                            participant_has_judge = True
                            break
                    if not participant_has_judge:
                        validation_errors.append(f"Participant '{participant.get('fname')} {participant.get('lname')}' must have a judge assigned")
                
                # 6. Check if all performances are managed
                performances_for_event = list(db.performances.find())
                if len(performances_for_event) == 0:
                    validation_errors.append("At least one performance must be created for the event")
                
                # If validation fails, show errors and return
                if validation_errors:
                    for error in validation_errors:
                        messages.error(request, error)
                    return redirect('send_request_to_authority')
                
                # If validation passes, collect all data and create plan request
                try:
                    # Collect all session data
                    plan_request_data = {
                        'event': selected_event,
                        'managed_volunteers': [],
                        'allocated_budgets': [],
                        'assigned_equipment': [],
                        'assigned_judges': [],
                        'managed_performances': [],
                        'status': 'REVIEW',
                        'confirmation_notes': confirmation_notes,
                        'requested_by': request.session.get('organiser_id'),
                        'requested_at': datetime.datetime.now()
                    }
                    
                    # Collect managed volunteers
                    for volunteer in db.volunteers.find():
                        if volunteer.get('assigned_to_judge') or volunteer.get('assigned_to_team'):
                            plan_request_data['managed_volunteers'].append(volunteer)
                    
                    # Collect allocated budgets
                    for allocation in db.event_budgets.find({'ename': selected_event_id}):
                        # Get related data
                        sponsor = db.sponsors.find_one({'id': allocation.get('sponsor')})
                        tier = db.sponsor_tiers.find_one({'tier_id': allocation.get('tier_id')})
                        organiser = db.organisers.find_one({'id': allocation.get('organiser')})
                        
                        allocation_with_details = allocation.copy()
                        allocation_with_details['sponsor'] = sponsor
                        allocation_with_details['tier'] = tier
                        allocation_with_details['organiser'] = organiser
                        plan_request_data['allocated_budgets'].append(allocation_with_details)
                    
                    # Collect assigned equipment
                    for assignment in db.event_equipment.find({'event_id': selected_event_id}):
                        equipment_item = db.equipment.find_one({'id': assignment.get('equipment_id')})
                        assignment_with_details = assignment.copy()
                        assignment_with_details['equipment'] = equipment_item
                        plan_request_data['assigned_equipment'].append(assignment_with_details)
                    
                    # Collect judge assignments
                    for assignment in db.judge_teams.find():
                        judge = db.judges.find_one({'id': assignment.get('judge_id')})
                        team = db.teams.find_one({'team_id': assignment.get('team_id')})
                        if judge and team and team.get('event_id') == selected_event_id:
                            plan_request_data['assigned_judges'].append({
                                'type': 'team',
                                'judge': judge,
                                'team': team,
                                'assignment': assignment
                            })
                    
                    for assignment in db.judge_participant.find({'event_id': selected_event_id}):
                        judge = db.judges.find_one({'id': assignment.get('judge_id')})
                        # Get participant details - try both integer and ObjectId queries
                        participant = None
                        participant_id = assignment.get('participant_id')
                        if isinstance(participant_id, int):
                            participant = db.participants.find_one({'id': participant_id})
                        else:
                            # Try MongoDB _id field
                            participant = db.participants.find_one({'_id': participant_id})
                        if judge and participant:
                            plan_request_data['assigned_judges'].append({
                                'type': 'participant',
                                'judge': judge,
                                'participant': participant,
                                'assignment': assignment
                            })
                    
                    # Collect managed performances
                    for performance in db.performances.find():
                        participant = db.participants.find_one({'id': performance.get('participant_id')})
                        equipment_item = db.equipment.find_one({'id': performance.get('equipment_id')})
                        if participant and participant.get('ename') == selected_event['ename']:
                            performance_with_details = performance.copy()
                            performance_with_details['participant'] = participant
                            performance_with_details['equipment'] = equipment_item
                            plan_request_data['managed_performances'].append(performance_with_details)
                    
                    # Store in plan_requests_by_organiser collection
                    db.plan_requests_by_organiser.insert_one(plan_request_data)
                    
                    # Clean up temporary data after successful review request creation
                    cleanup_temporary_data(selected_event_id, selected_event['ename'])
                    
                    # Update event status to pending confirmation
                    result = db.events.update_one(
                        {'id': selected_event_id},
                        {'$set': {
                            'status': 'pending_confirmation',
                            'confirmation_notes': confirmation_notes,
                            'confirmation_requested_by': request.session.get('organiser_id'),
                            'confirmation_requested_at': datetime.datetime.now()
                        }}
                    )
                    
                    if result.modified_count > 0:
                        messages.success(request, f'Event confirmation request submitted successfully! All temporary data has been cleaned up.')
                    else:
                        messages.error(request, 'Event not found or no changes made')
                        
                except Exception as e:
                    messages.error(request, f'Error creating plan request: {str(e)}')
            
            # Check if it's delete volunteer-judge assignment
            elif request.POST.get('action') == 'delete_volunteer_judge':
                volunteer_regno = request.POST.get('volunteer_regno')
                
                # Remove judge assignment from volunteer
                result = db.volunteers.update_one(
                    {'regno': volunteer_regno},
                    {'$unset': {'assigned_to_judge': ''}}
                )
                
                if result.modified_count > 0:
                    messages.success(request, f'Judge assignment removed from volunteer {volunteer_regno}')
                else:
                    messages.error(request, 'Volunteer not found or no changes made')
            
            # Check if it's delete volunteer-team assignment
            elif request.POST.get('action') == 'delete_volunteer_team':
                volunteer_regno = request.POST.get('volunteer_regno')
                
                # Remove team assignment from volunteer
                result = db.volunteers.update_one(
                    {'regno': volunteer_regno},
                    {'$unset': {'assigned_to_team': ''}}
                )
                
                if result.modified_count > 0:
                    messages.success(request, f'Team assignment removed from volunteer {volunteer_regno}')
                else:
                    messages.error(request, 'Volunteer not found or no changes made')
            
            # Check if it's delete budget allocation
            elif request.POST.get('action') == 'delete_budget_allocation':
                try:
                    budget_id_str = request.POST.get('budget_id')
                    if not budget_id_str or budget_id_str.strip() == '':
                        messages.error(request, 'Budget ID is empty or missing')
                        return redirect('send_request_to_authority')
                    
                    # Try to delete using custom 'id' field first (as integer)
                    try:
                        budget_id = int(budget_id_str)
                        result = db.event_budgets.delete_one({'id': budget_id})
                    except ValueError:
                        # If it's not an integer, try as MongoDB ObjectId
                        from bson import ObjectId
                        result = db.event_budgets.delete_one({'_id': ObjectId(budget_id_str)})
                    
                    if result.deleted_count > 0:
                        messages.success(request, 'Budget allocation deleted')
                    else:
                        messages.error(request, 'Budget allocation not found')
                except Exception as e:
                    messages.error(request, f'Error deleting budget allocation: {str(e)}')
            
            # Check if it's delete equipment assignment
            elif request.POST.get('action') == 'delete_equipment_assignment':
                try:
                    assignment_id_str = request.POST.get('assignment_id')
                    if not assignment_id_str or assignment_id_str.strip() == '':
                        messages.error(request, 'Assignment ID is empty or missing')
                        return redirect('send_request_to_authority')
                    
                    # Try to delete using custom 'id' field first (as integer)
                    try:
                        assignment_id = int(assignment_id_str)
                        result = db.event_equipment.delete_one({'id': assignment_id})
                    except ValueError:
                        # If it's not an integer, try as MongoDB ObjectId
                        from bson import ObjectId
                        result = db.event_equipment.delete_one({'_id': ObjectId(assignment_id_str)})
                    
                    if result.deleted_count > 0:
                        messages.success(request, 'Equipment assignment deleted')
                    else:
                        messages.error(request, 'Equipment assignment not found')
                except Exception as e:
                    messages.error(request, f'Error deleting equipment assignment: {str(e)}')
            
            # Check if it's delete judge-team assignment
            elif request.POST.get('action') == 'delete_judge_team':
                try:
                    # Handle judge_id conversion - try both integer and ObjectId
                    judge_id_str = request.POST.get('judge_id')
                    if not judge_id_str or judge_id_str.strip() == '':
                        messages.error(request, 'Judge ID is empty or missing')
                        return redirect('send_request_to_authority')
                    
                    try:
                        judge_id = int(judge_id_str)
                    except ValueError:
                        # If it's not an integer, try as MongoDB ObjectId
                        from bson import ObjectId
                        judge_id = ObjectId(judge_id_str)
                    
                    team_id = request.POST.get('team_id')
                    result = db.judge_teams.delete_one({'judge_id': judge_id, 'team_id': team_id})
                    if result.deleted_count > 0:
                        messages.success(request, 'Judge-team assignment deleted')
                    else:
                        messages.error(request, 'Judge-team assignment not found')
                except Exception as e:
                    messages.error(request, f'Error deleting judge-team assignment: {str(e)}')
            
            # Check if it's delete judge-participant assignment
            elif request.POST.get('action') == 'delete_judge_participant':
                try:
                    # Handle judge_id conversion - try both integer and ObjectId
                    judge_id_str = request.POST.get('judge_id')
                    if not judge_id_str or judge_id_str.strip() == '':
                        messages.error(request, 'Judge ID is empty or missing')
                        return redirect('send_request_to_authority')
                    
                    try:
                        judge_id = int(judge_id_str)
                    except ValueError:
                        # If it's not an integer, try as MongoDB ObjectId
                        from bson import ObjectId
                        judge_id = ObjectId(judge_id_str)
                    
                    # Handle participant_id conversion - try both integer and ObjectId
                    participant_id_str = request.POST.get('participant_id')
                    if not participant_id_str or participant_id_str.strip() == '':
                        messages.error(request, 'Participant ID is empty or missing')
                        return redirect('send_request_to_authority')
                    
                    try:
                        participant_id = int(participant_id_str)
                    except ValueError:
                        # If it's not an integer, try as MongoDB ObjectId
                        from bson import ObjectId
                        participant_id = ObjectId(participant_id_str)
                    
                    result = db.judge_participant.delete_one({'judge_id': judge_id, 'participant_id': participant_id})
                    if result.deleted_count > 0:
                        messages.success(request, 'Judge-participant assignment deleted')
                    else:
                        messages.error(request, 'Judge-participant assignment not found')
                except Exception as e:
                    messages.error(request, f'Error deleting judge-participant assignment: {str(e)}')
            
            # Check if it's delete performance
            elif request.POST.get('action') == 'delete_performance':
                try:
                    performance_id_str = request.POST.get('performance_id')
                    if not performance_id_str or performance_id_str.strip() == '':
                        messages.error(request, 'Performance ID is empty or missing')
                        return redirect('send_request_to_authority')
                    
                    # Try to delete using custom 'id' field first (as integer)
                    try:
                        performance_id = int(performance_id_str)
                        result = db.performances.delete_one({'id': performance_id})
                    except ValueError:
                        # If it's not an integer, try as MongoDB ObjectId
                        from bson import ObjectId
                        result = db.performances.delete_one({'_id': ObjectId(performance_id_str)})
                    
                    if result.deleted_count > 0:
                        messages.success(request, 'Performance deleted')
                    else:
                        messages.error(request, 'Performance not found')
                except Exception as e:
                    messages.error(request, f'Error deleting performance: {str(e)}')
            
        
        # Fetch all related data
        volunteers = list(db.volunteers.find())
        judges = list(db.judges.find())
        teams = list(db.teams.find())
        sponsors = list(db.sponsors.find())
        equipment = list(db.equipment.find())
        participants = list(db.participants.find())
        
        # Filter out already assigned items for dropdowns
        # Get existing assignments
        existing_volunteer_judge_assignments = set()
        existing_volunteer_team_assignments = set()
        existing_judge_team_assignments = set()
        existing_judge_participant_assignments = set()
        
        # Track volunteer-judge assignments
        for volunteer in volunteers:
            if volunteer.get('assigned_to_judge'):
                existing_volunteer_judge_assignments.add(volunteer['regno'])
            if volunteer.get('assigned_to_team'):
                existing_volunteer_team_assignments.add(volunteer['regno'])
        
        # Track judge-team assignments
        for assignment in db.judge_teams.find():
            existing_judge_team_assignments.add((assignment.get('judge_id'), assignment.get('team_id')))
        
        # Track judge-participant assignments
        for assignment in db.judge_participant.find():
            existing_judge_participant_assignments.add((assignment.get('judge_id'), assignment.get('participant_id')))
        
        # Filter volunteers for judge assignment (exclude already assigned)
        available_volunteers_for_judge = [v for v in volunteers if v['regno'] not in existing_volunteer_judge_assignments]
        
        # Filter volunteers for team assignment (exclude already assigned)
        available_volunteers_for_team = [v for v in volunteers if v['regno'] not in existing_volunteer_team_assignments]
        
        # Filter judges for team assignment (exclude already assigned)
        available_judges_for_team = []
        for judge in judges:
            if judge.get('ename') == selected_event['ename']:
                judge_id = judge.get('id') or judge.get('_id')
                if judge_id:
                    for team in teams:
                        if team.get('event_id') == selected_event_id:
                            team_id = team.get('team_id')
                            if team_id and (judge_id, team_id) not in existing_judge_team_assignments:
                                available_judges_for_team.append(judge)
                                break
        
        # Filter judges for participant assignment (exclude already assigned)
        available_judges_for_participant = []
        event_participants = [p for p in participants if p.get('ename') == selected_event['ename']]
        for judge in judges:
            if judge.get('ename') == selected_event['ename']:
                judge_id = judge.get('id') or judge.get('_id')
                if judge_id:
                    for participant in event_participants:
                        participant_id = participant.get('id') or participant.get('_id')
                        if participant_id and (judge_id, participant_id) not in existing_judge_participant_assignments:
                            available_judges_for_participant.append(judge)
                            break
        
        # Filter teams for judge assignment (exclude already assigned)
        available_teams_for_judge = []
        for team in teams:
            if team.get('event_id') == selected_event_id:
                team_id = team.get('team_id')
                if team_id:
                    for judge in judges:
                        if judge.get('ename') == selected_event['ename']:
                            judge_id = judge.get('id') or judge.get('_id')
                            if judge_id and (judge_id, team_id) not in existing_judge_team_assignments:
                                available_teams_for_judge.append(team)
                                break
        
        # Filter participants for judge assignment (exclude already assigned)
        available_participants_for_judge = []
        for participant in event_participants:
            participant_id = participant.get('id') or participant.get('_id')
            if participant_id:
                for judge in judges:
                    if judge.get('ename') == selected_event['ename']:
                        judge_id = judge.get('id') or judge.get('_id')
                        if judge_id and (judge_id, participant_id) not in existing_judge_participant_assignments:
                            available_participants_for_judge.append(participant)
                            break
        
        # Fetch budget allocations for this event
        budget_allocations = []
        total_budget = 0
        
        for allocation in db.event_budgets.find({'ename': selected_event_id}):
            # Get sponsor details
            sponsor = db.sponsors.find_one({'id': allocation.get('sponsor')})
            # Get tier details
            tier = db.sponsor_tiers.find_one({'tier_id': allocation.get('tier_id')})
            # Get organiser details
            organiser = db.organisers.find_one({'id': allocation.get('organiser')})
            
            if sponsor and tier and organiser:
                allocation_with_details = allocation.copy()
                allocation_with_details['sponsor'] = sponsor
                allocation_with_details['tier'] = tier
                allocation_with_details['organiser'] = organiser
                # Ensure allocation has an 'id' field (use custom id or MongoDB _id)
                if 'id' not in allocation_with_details or allocation_with_details['id'] is None:
                    allocation_with_details['id'] = str(allocation_with_details.get('_id', ''))
                
                budget_allocations.append(allocation_with_details)
                total_budget += allocation.get('allotted_amount', 0)
        
        # Fetch equipment assignments for this event
        equipment_assignments = []
        total_equipment_quantity = 0
        
        for assignment in db.event_equipment.find({'event_id': selected_event_id}):
            # Get equipment details
            equipment_item = db.equipment.find_one({'id': assignment.get('equipment_id')})
            
            if equipment_item:
                assignment_with_details = assignment.copy()
                assignment_with_details['equipment'] = equipment_item
                
                # Ensure assignment has an 'id' field (use custom id or MongoDB _id)
                if 'id' not in assignment_with_details or assignment_with_details['id'] is None:
                    assignment_with_details['id'] = str(assignment_with_details.get('_id', ''))
                
                equipment_assignments.append(assignment_with_details)
                total_equipment_quantity += assignment.get('equipment_qty', 0)
        
        # Fetch judge assignments for this event
        judge_team_assignments = []
        judge_participant_assignments = []
        
        # Get judge-team assignments
        for assignment in db.judge_teams.find():
            # Get judge details - try both integer and ObjectId queries
            judge = None
            judge_id = assignment.get('judge_id')
            if isinstance(judge_id, int):
                judge = db.judges.find_one({'id': judge_id})
            else:
                # Try MongoDB _id field
                judge = db.judges.find_one({'_id': judge_id})
            
            team = db.teams.find_one({'team_id': assignment.get('team_id')})
            
            if judge and team and judge.get('ename') == selected_event['ename'] and team.get('event_id') == selected_event_id:
                # Ensure judge has an 'id' field (use custom id or MongoDB _id)
                if 'id' not in judge or judge['id'] is None:
                    judge['id'] = str(judge.get('_id', ''))
                
                judge_team_assignments.append({
                    'judge': judge,
                    'team': team
                })
        
        # Get judge-participant assignments
        for assignment in db.judge_participant.find({'event_id': selected_event_id}):
            # Get judge details - try both integer and ObjectId queries
            judge = None
            judge_id = assignment.get('judge_id')
            if isinstance(judge_id, int):
                judge = db.judges.find_one({'id': judge_id})
            else:
                # Try MongoDB _id field
                judge = db.judges.find_one({'_id': judge_id})
            
            # Get participant details - try both integer and ObjectId queries
            participant = None
            participant_id = assignment.get('participant_id')
            if isinstance(participant_id, int):
                participant = db.participants.find_one({'id': participant_id})
            else:
                # Try MongoDB _id field
                participant = db.participants.find_one({'_id': participant_id})
            
            if judge and participant and judge.get('ename') == selected_event['ename'] and participant.get('ename') == selected_event['ename']:
                # Ensure participant has an 'id' field (use custom id or MongoDB _id)
                if 'id' not in participant or participant['id'] is None:
                    participant['id'] = str(participant.get('_id', ''))
                
                # Ensure judge has an 'id' field (use custom id or MongoDB _id)
                if 'id' not in judge or judge['id'] is None:
                    judge['id'] = str(judge.get('_id', ''))
                
                judge_participant_assignments.append({
                    'judge': judge,
                    'participant': participant
                })
        
        # Fetch performances for this event
        performances = []
        
        for performance in db.performances.find():
            # Get participant details - try both integer and ObjectId queries
            participant = None
            participant_id = performance.get('participant_id')
            if isinstance(participant_id, int):
                participant = db.participants.find_one({'id': participant_id})
            else:
                # Try MongoDB _id field
                participant = db.participants.find_one({'_id': participant_id})
            
            # Get equipment details - try both integer and ObjectId queries
            equipment_item = None
            equipment_id = performance.get('equipment_id')
            if isinstance(equipment_id, int):
                equipment_item = db.equipment.find_one({'id': equipment_id})
            else:
                # Try MongoDB _id field
                equipment_item = db.equipment.find_one({'_id': equipment_id})
            
            if participant and equipment_item and participant.get('ename') == selected_event['ename']:
                performance_with_details = performance.copy()
                performance_with_details['participant'] = participant
                performance_with_details['equipment'] = equipment_item
                # Ensure performance has an 'id' field (use custom id or MongoDB _id)
                if 'id' not in performance_with_details or performance_with_details['id'] is None:
                    performance_with_details['id'] = str(performance_with_details.get('_id', ''))
                
                performances.append(performance_with_details)
        
        # Fetch assigned volunteers for current event
        assigned_volunteers_to_judges = []
        assigned_volunteers_to_teams = []
        
        for volunteer in volunteers:
            if volunteer.get('assigned_to_judge'):
                # Find the judge details
                judge = db.judges.find_one({'regno': volunteer['assigned_to_judge']})
                if judge and judge.get('ename') == selected_event['ename']:
                    assigned_volunteers_to_judges.append({
                        'volunteer': volunteer,
                        'judge': judge
                    })
            
            if volunteer.get('assigned_to_team'):
                # Find the team details
                team = db.teams.find_one({'team_id': volunteer['assigned_to_team']})
                if team and team.get('event_id') == selected_event_id:
                    assigned_volunteers_to_teams.append({
                        'volunteer': volunteer,
                        'team': team
                    })
        
        context = {
            'selected_event': selected_event,
            'volunteers': volunteers,
            'judges': judges,
            'teams': teams,
            'sponsors': sponsors,
            'equipment': equipment,
            'participants': participants,
            'budget_allocations': budget_allocations,
            'total_budget': total_budget,
            'equipment_assignments': equipment_assignments,
            'total_equipment_quantity': total_equipment_quantity,
            'judge_team_assignments': judge_team_assignments,
            'judge_participant_assignments': judge_participant_assignments,
            'performances': performances,
            'assigned_volunteers_to_judges': assigned_volunteers_to_judges,
            'assigned_volunteers_to_teams': assigned_volunteers_to_teams,
            'review_notes': request.session.get('review_notes', ''),
            # Filtered lists for dropdowns
            'available_volunteers_for_judge': available_volunteers_for_judge,
            'available_volunteers_for_team': available_volunteers_for_team,
            'available_judges_for_team': available_judges_for_team,
            'available_judges_for_participant': available_judges_for_participant,
            'available_teams_for_judge': available_teams_for_judge,
            'available_participants_for_judge': available_participants_for_judge,
        }
        
        return render(request, 'events/send_request_to_authority.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading event data: {str(e)}')
        return redirect('organiser_home_page')

def allocate_event_budget_page(request):
    """Display budget allocation page for selected event"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    # Get selected event from session
    selected_event_id = request.session.get('selected_event_id')
    if not selected_event_id:
        messages.error(request, 'No event selected. Please create a review request first.')
        return redirect('organiser_home_page')
    
    try:
        # Get the selected event
        selected_event = db.events.find_one({'id': selected_event_id})
        if not selected_event:
            messages.error(request, 'Selected event not found.')
            return redirect('organiser_home_page')
        
        # Handle POST request for budget allocation
        if request.method == 'POST':
            try:
                sponsor_id = int(request.POST.get('sponsor_id'))
                tier_id = request.POST.get('tier_id')
                allotted_amount = float(request.POST.get('allotted_amount'))
                organiser_id = request.session.get('organiser_id')
                
                # Get next budget ID
                last_budget = db.event_budgets.find().sort('id', -1).limit(1)
                next_id = 1
                if last_budget.count() > 0:
                    next_id = last_budget[0]['id'] + 1
                
                # Create budget document
                budget_doc = {
                    'id': next_id,
                    'allotted_amount': allotted_amount,
                    'organiser': organiser_id,
                    'ename': selected_event_id,
                    'sponsor': sponsor_id
                }
                
                # Insert into MongoDB
                db.event_budgets.insert_one(budget_doc)
                
                messages.success(request, f'Budget of ₹{allotted_amount} allocated to event {selected_event_id}')
                return redirect('send_request_to_authority')
                
            except Exception as e:
                messages.error(request, f'Error allocating budget: {str(e)}')
        
        # Fetch sponsors and sponsor tiers for the selected event
        sponsors = list(db.sponsors.find({'ename': selected_event['ename']}))
        sponsor_tiers = list(db.sponsor_tiers.find())
        
        context = {
            'selected_event': selected_event,
            'sponsors': sponsors,
            'sponsor_tiers': sponsor_tiers
        }
        
        return render(request, 'events/allocate_budget.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading budget allocation page: {str(e)}')
        return redirect('organiser_home_page')

def create_sponsor_tier(request):
    """Create a new sponsor tier"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            tier_name = request.POST.get('tier_name')
            benefits_text = request.POST.get('benefits', '')
            provisions_text = request.POST.get('provisions', '')
            
            # Convert comma-separated strings to lists
            benefits = [benefit.strip() for benefit in benefits_text.split(',') if benefit.strip()]
            provisions = [provision.strip() for provision in provisions_text.split(',') if provision.strip()]
            
            # Get next tier ID
            last_tier = db.sponsor_tiers.find().sort('id', -1).limit(1)
            next_id = 1
            if last_tier.count() > 0:
                next_id = last_tier[0]['id'] + 1
            
            # Create sponsor tier document (using MongoDB _id, not tier_id)
            tier_doc = {
                'id': next_id,
                'tier_name': tier_name,
                'benefits': benefits,
                'provisions': provisions
            }
            
            # Insert into MongoDB
            db.sponsor_tiers.insert_one(tier_doc)
            
            messages.success(request, f'Sponsor tier "{tier_name}" created successfully!')
            return redirect('send_request_to_authority')
            
        except Exception as e:
            messages.error(request, f'Error creating sponsor tier: {str(e)}')
    
    return redirect('send_request_to_authority')

def assign_equipment_to_event(request):
    """Assign equipment to an event"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            event_id = int(request.POST.get('event_id'))
            equipment_id = int(request.POST.get('equipment_id'))
            allocation_quantity = int(request.POST.get('allocation_quantity'))
            
            # Get next event_equipment ID
            last_assignment = db.event_equipment.find().sort('id', -1).limit(1)
            next_id = 1
            if last_assignment.count() > 0:
                next_id = last_assignment[0]['id'] + 1
            
            # Create equipment assignment document
            assignment_doc = {
                'id': next_id,
                'event_id': event_id,
                'equipment_id': equipment_id,
                'equipment_qty': allocation_quantity
            }
            
            # Insert into MongoDB
            db.event_equipment.insert_one(assignment_doc)
            
            messages.success(request, f'Equipment {equipment_id} assigned to event {event_id}')
            return redirect('organiser_home_page')
            
        except Exception as e:
            messages.error(request, f'Error assigning equipment: {str(e)}')
    
    return redirect('organiser_home_page')


def manage_volunteers(request):
    """Manage volunteers for a specific event"""
    if not request.session.get("is_organiser", False):
        return redirect("organiser_login")
    
    # Get selected event from session
    selected_event_id = request.session.get('selected_event_id')
    if not selected_event_id:
        messages.error(request, 'No event selected. Please create a review request first.')
        return redirect('organiser_home_page')
    
    try:
        # Get the selected event
        selected_event = db.events.find_one({'id': selected_event_id})
        if not selected_event:
            messages.error(request, 'Selected event not found.')
            return redirect('organiser_home_page')
        
        # Handle POST requests for volunteer assignments
        if request.method == 'POST':
            # Check if it's volunteer to judge assignment
            if 'volunteer_regno' in request.POST and 'judge_regno' in request.POST:
                volunteer_regno = request.POST.get('volunteer_regno')
                judge_regno = request.POST.get('judge_regno')
                
                # Update volunteer with assigned judge
                result = db.volunteers.update_one(
                    {'regno': volunteer_regno},
                    {'$set': {'assigned_to_judge': judge_regno}}
                )
                
                if result.modified_count > 0:
                    messages.success(request, f'Volunteer {volunteer_regno} assigned to judge {judge_regno}')
                else:
                    messages.error(request, 'Volunteer not found or no changes made')
            
            # Check if it's volunteer to team assignment
            elif 'volunteer_regno' in request.POST and 'assigned_to_team' in request.POST:
                volunteer_regno = request.POST.get('volunteer_regno')
                team_id = request.POST.get('assigned_to_team')
                
                # Update volunteer with assigned team
                result = db.volunteers.update_one(
                    {'regno': volunteer_regno},
                    {'$set': {'assigned_to_team': team_id}}
                )
                
                if result.modified_count > 0:
                    messages.success(request, f'Volunteer {volunteer_regno} assigned to team {team_id}')
                else:
                    messages.error(request, 'Volunteer not found or no changes made')
            
            # Check if it's delete volunteer-judge assignment
            elif request.POST.get('action') == 'delete_volunteer_judge':
                volunteer_regno = request.POST.get('volunteer_regno')
                
                # Remove judge assignment from volunteer
                result = db.volunteers.update_one(
                    {'regno': volunteer_regno},
                    {'$unset': {'assigned_to_judge': ''}}
                )
                
                if result.modified_count > 0:
                    messages.success(request, f'Judge assignment removed from volunteer {volunteer_regno}')
                else:
                    messages.error(request, 'Volunteer not found or no changes made')
            
            # Check if it's delete volunteer-team assignment
            elif request.POST.get('action') == 'delete_volunteer_team':
                volunteer_regno = request.POST.get('volunteer_regno')
                
                # Remove team assignment from volunteer
                result = db.volunteers.update_one(
                    {'regno': volunteer_regno},
                    {'$unset': {'assigned_to_team': ''}}
                )
                
                if result.modified_count > 0:
                    messages.success(request, f'Team assignment removed from volunteer {volunteer_regno}')
                else:
                    messages.error(request, 'Volunteer not found or no changes made')
        
        # Fetch all related data
        volunteers = list(db.volunteers.find())
        judges = list(db.judges.find())
        teams = list(db.teams.find())
        
        # Filter out already assigned items for dropdowns
        existing_volunteer_judge_assignments = set()
        existing_volunteer_team_assignments = set()
        
        # Track volunteer-judge assignments
        for volunteer in volunteers:
            if volunteer.get('assigned_to_judge'):
                existing_volunteer_judge_assignments.add(volunteer['regno'])
            if volunteer.get('assigned_to_team'):
                existing_volunteer_team_assignments.add(volunteer['regno'])
        
        # Filter volunteers for judge assignment (exclude already assigned)
        available_volunteers_for_judge = [v for v in volunteers if v['regno'] not in existing_volunteer_judge_assignments]
        
        # Filter volunteers for team assignment (exclude already assigned)
        available_volunteers_for_team = [v for v in volunteers if v['regno'] not in existing_volunteer_team_assignments]
        
        # Fetch assigned volunteers for current event
        assigned_volunteers_to_judges = []
        assigned_volunteers_to_teams = []
        
        for volunteer in volunteers:
            if volunteer.get('assigned_to_judge'):
                # Find the judge details
                judge = db.judges.find_one({'regno': volunteer['assigned_to_judge']})
                if judge and judge.get('ename') == selected_event['ename']:
                    assigned_volunteers_to_judges.append({
                        'volunteer': volunteer,
                        'judge': judge
                    })
            
            if volunteer.get('assigned_to_team'):
                # Find the team details
                team = db.teams.find_one({'team_id': volunteer['assigned_to_team']})
                if team and team.get('event_id') == selected_event_id:
                    assigned_volunteers_to_teams.append({
                        'volunteer': volunteer,
                        'team': team
                    })
        
        context = {
            'selected_event': selected_event,
            'volunteers': volunteers,
            'judges': judges,
            'teams': teams,
            'assigned_volunteers_to_judges': assigned_volunteers_to_judges,
            'assigned_volunteers_to_teams': assigned_volunteers_to_teams,
            # Filtered lists for dropdowns
            'available_volunteers_for_judge': available_volunteers_for_judge,
            'available_volunteers_for_team': available_volunteers_for_team,
        }
        
        return render(request, 'events/manage_volunteers.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading volunteer management: {str(e)}')
        return redirect('organiser_home_page')


def allocate_event_budget_dedicated(request):
    """Dedicated page for allocating event budget"""
    if not request.session.get("is_organiser", False):
        return redirect("organiser_login")
    
    # Get selected event from session
    selected_event_id = request.session.get('selected_event_id')
    if not selected_event_id:
        messages.error(request, 'No event selected. Please create a review request first.')
        return redirect('organiser_home_page')
    
    try:
        # Get the selected event
        selected_event = db.events.find_one({'id': selected_event_id})
        if not selected_event:
            messages.error(request, 'Selected event not found.')
            return redirect('organiser_home_page')
        
        # Handle POST requests for budget allocation
        if request.method == 'POST':
            action = request.POST.get('action')
            
            if action == 'delete_budget_allocation':
                budget_id = int(request.POST.get('budget_id'))
                result = db.event_budgets.delete_one({'id': budget_id})
                if result.deleted_count > 0:
                    messages.success(request, 'Budget allocation deleted')
                else:
                    messages.error(request, 'Budget allocation not found')
            else:
                # Create new budget allocation
                try:
                    sponsor_id = int(request.POST.get('sponsor_id'))
                    tier_id = request.POST.get('tier_id')
                    allotted_amount = float(request.POST.get('allotted_amount'))
                    organiser_id = request.session.get('organiser_id')
                    
                    # Get next budget ID
                    last_budget = db.event_budgets.find().sort('id', -1).limit(1)
                    next_id = 1
                    if last_budget.count() > 0:
                        next_id = last_budget[0]['id'] + 1
                    
                    # Create budget document
                    budget_doc = {
                        'id': next_id,
                        'allotted_amount': allotted_amount,
                        'organiser': organiser_id,
                        'ename': selected_event_id,
                        'sponsor': sponsor_id,
                        'tier_id': tier_id
                    }
                    
                    # Insert into MongoDB
                    db.event_budgets.insert_one(budget_doc)
                    
                    messages.success(request, f'Budget of ₹{allotted_amount} allocated successfully!')
                    
                except Exception as e:
                    messages.error(request, f'Error allocating budget: {str(e)}')
        
        # Fetch sponsors and sponsor tiers for the selected event
        sponsors = list(db.sponsors.find({'ename': selected_event['ename']}))
        sponsor_tiers = list(db.sponsor_tiers.find())
        
        # Fetch existing budget allocations for this event
        budget_allocations = []
        total_budget = 0
        
        for allocation in db.event_budgets.find({'ename': selected_event_id}):
            # Get sponsor details
            sponsor = db.sponsors.find_one({'id': allocation.get('sponsor')})
            # Get tier details
            tier = db.sponsor_tiers.find_one({'tier_id': allocation.get('tier_id')})
            # Get organiser details
            organiser = db.organisers.find_one({'id': allocation.get('organiser')})
            
            if sponsor and tier and organiser:
                allocation_with_details = allocation.copy()
                allocation_with_details['sponsor'] = sponsor
                allocation_with_details['tier'] = tier
                allocation_with_details['organiser'] = organiser
                # Ensure allocation has an 'id' field (use custom id or MongoDB _id)
                if 'id' not in allocation_with_details or allocation_with_details['id'] is None:
                    allocation_with_details['id'] = str(allocation_with_details.get('_id', ''))
                
                budget_allocations.append(allocation_with_details)
                total_budget += allocation.get('allotted_amount', 0)
        
        context = {
            'selected_event': selected_event,
            'sponsors': sponsors,
            'sponsor_tiers': sponsor_tiers,
            'budget_allocations': budget_allocations,
            'total_budget': total_budget
        }
        
        return render(request, 'events/allocate_event_budget_dedicated.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading budget allocation page: {str(e)}')
    return redirect('organiser_home_page')


def create_sponsor_tier_dedicated(request):
    """Dedicated page for creating sponsor tiers"""
    if not request.session.get("is_organiser", False):
        return redirect("organiser_login")
    
    # Get selected event from session
    selected_event_id = request.session.get('selected_event_id')
    if not selected_event_id:
        messages.error(request, 'No event selected. Please create a review request first.')
        return redirect('organiser_home_page')
    
    try:
        # Get the selected event
        selected_event = db.events.find_one({'id': selected_event_id})
        if not selected_event:
            messages.error(request, 'Selected event not found.')
            return redirect('organiser_home_page')
        
        # Handle POST requests
        if request.method == 'POST':
            action = request.POST.get('action')
            
            if action == 'delete_sponsor_tier':
                tier_id = request.POST.get('tier_id')
                result = db.sponsor_tiers.delete_one({'tier_id': tier_id})
                if result.deleted_count > 0:
                    messages.success(request, f'Sponsor tier {tier_id} deleted')
                else:
                    messages.error(request, 'Sponsor tier not found')
            else:
                # Create new sponsor tier
                try:
                    tier_name = request.POST.get('tier_name')
                    benefits_text = request.POST.get('benefits', '')
                    provisions_text = request.POST.get('provisions', '')
                    
                    # Convert comma-separated strings to lists
                    benefits = [benefit.strip() for benefit in benefits_text.split(',') if benefit.strip()]
                    provisions = [provision.strip() for provision in provisions_text.split(',') if provision.strip()]
                    
                    # Get next tier ID
                    last_tier = db.sponsor_tiers.find().sort('id', -1).limit(1)
                    next_id = 1
                    if last_tier.count() > 0:
                        next_id = last_tier[0]['id'] + 1
                    
                    # Generate tier_id
                    tier_id = f"TIER{next_id}"
                    
                    # Create sponsor tier document
                    tier_doc = {
                        'id': next_id,
                        'tier_id': tier_id,
                        'tier_name': tier_name,
                        'benefits': benefits,
                        'provisions': provisions
                    }
                    
                    # Insert into MongoDB
                    db.sponsor_tiers.insert_one(tier_doc)
                    
                    messages.success(request, f'Sponsor tier "{tier_name}" created successfully!')
                    
                except Exception as e:
                    messages.error(request, f'Error creating sponsor tier: {str(e)}')
        
        # Fetch sponsor tiers and sponsors
        sponsor_tiers = list(db.sponsor_tiers.find())
        sponsors = list(db.sponsors.find())
        
        context = {
            'selected_event': selected_event,
            'sponsor_tiers': sponsor_tiers,
            'sponsors': sponsors
        }
        
        return render(request, 'events/create_sponsor_tier_dedicated.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading sponsor tier page: {str(e)}')
        return redirect('organiser_home_page')


def assign_equipment_dedicated(request):
    """Dedicated page for assigning equipment to events"""
    if not request.session.get("is_organiser", False):
        return redirect("organiser_login")
    
    # Get selected event from session
    selected_event_id = request.session.get('selected_event_id')
    if not selected_event_id:
        messages.error(request, 'No event selected. Please create a review request first.')
        return redirect('organiser_home_page')
    
    try:
        # Get the selected event
        selected_event = db.events.find_one({'id': selected_event_id})
        if not selected_event:
            messages.error(request, 'Selected event not found.')
            return redirect('organiser_home_page')
        
        # Handle POST requests
        if request.method == 'POST':
            action = request.POST.get('action')
            
            if action == 'delete_equipment_assignment':
                assignment_id = int(request.POST.get('assignment_id'))
                result = db.event_equipment.delete_one({'id': assignment_id})
                if result.deleted_count > 0:
                    messages.success(request, 'Equipment assignment deleted')
                else:
                    messages.error(request, 'Equipment assignment not found')
            else:
                # Create new equipment assignment
                try:
                    equipment_id = int(request.POST.get('equipment_id'))
                    allocation_quantity = int(request.POST.get('allocation_quantity'))
                    allocation_notes = request.POST.get('allocation_notes', '')
                    
                    # Get next event_equipment ID
                    last_assignment = db.event_equipment.find().sort('id', -1).limit(1)
                    next_id = 1
                    if last_assignment.count() > 0:
                        next_id = last_assignment[0]['id'] + 1
                    
                    # Create equipment assignment document
                    assignment_doc = {
                        'id': next_id,
                        'event_id': selected_event_id,
                        'equipment_id': equipment_id,
                        'equipment_qty': allocation_quantity,
                        'allocation_notes': allocation_notes
                    }
                    
                    # Insert into MongoDB
                    db.event_equipment.insert_one(assignment_doc)
                    
                    messages.success(request, f'Equipment {equipment_id} assigned to event {selected_event_id}')
                    
                except Exception as e:
                    messages.error(request, f'Error assigning equipment: {str(e)}')
        
        # Fetch equipment and existing assignments
        equipment = list(db.equipment.find())
        
        # Fetch existing equipment assignments for this event
        equipment_assignments = []
        total_quantity = 0
        
        for assignment in db.event_equipment.find({'event_id': selected_event_id}):
            # Get equipment details
            equipment_item = db.equipment.find_one({'id': assignment.get('equipment_id')})
            
            if equipment_item:
                assignment_with_details = assignment.copy()
                assignment_with_details['equipment'] = equipment_item
                equipment_assignments.append(assignment_with_details)
                total_quantity += assignment.get('equipment_qty', 0)
        
        context = {
            'selected_event': selected_event,
            'equipment': equipment,
            'equipment_assignments': equipment_assignments,
            'total_quantity': total_quantity
        }
        
        return render(request, 'events/assign_equipment_dedicated.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading equipment assignment page: {str(e)}')
        return redirect('organiser_home_page')


def assign_judge_dedicated(request):
    """Dedicated page for assigning judges to teams/participants"""
    if not request.session.get("is_organiser", False):
        return redirect("organiser_login")
    
    # Get selected event from session
    selected_event_id = request.session.get('selected_event_id')
    if not selected_event_id:
        messages.error(request, 'No event selected. Please create a review request first.')
        return redirect('organiser_home_page')
    
    try:
        # Get the selected event
        selected_event = db.events.find_one({'id': selected_event_id})
        if not selected_event:
            messages.error(request, 'Selected event not found.')
            return redirect('organiser_home_page')
        
        # Handle POST requests
        if request.method == 'POST':
            action = request.POST.get('action')
            
            if action == 'delete_judge_team':
                judge_id = int(request.POST.get('judge_id'))
                team_id = request.POST.get('team_id')
                result = db.judge_teams.delete_one({'judge_id': judge_id, 'team_id': team_id})
                if result.deleted_count > 0:
                    messages.success(request, 'Judge-team assignment deleted')
                else:
                    messages.error(request, 'Judge-team assignment not found')
            
            elif action == 'delete_judge_participant':
                try:
                    # Handle judge_id conversion - try both integer and ObjectId
                    judge_id_str = request.POST.get('judge_id')
                    if not judge_id_str or judge_id_str.strip() == '':
                        messages.error(request, 'Judge ID is empty or missing')
                        return redirect('assign_judge_dedicated')
                    
                    try:
                        judge_id = int(judge_id_str)
                    except ValueError:
                        # If it's not an integer, try as MongoDB ObjectId
                        from bson import ObjectId
                        judge_id = ObjectId(judge_id_str)
                    
                    # Handle participant_id conversion - try both integer and ObjectId
                    participant_id_str = request.POST.get('participant_id')
                    if not participant_id_str or participant_id_str.strip() == '':
                        messages.error(request, 'Participant ID is empty or missing')
                        return redirect('assign_judge_dedicated')
                    
                    try:
                        participant_id = int(participant_id_str)
                    except ValueError:
                        # If it's not an integer, try as MongoDB ObjectId
                        from bson import ObjectId
                        participant_id = ObjectId(participant_id_str)
                    
                    result = db.judge_participant.delete_one({'judge_id': judge_id, 'participant_id': participant_id})
                    if result.deleted_count > 0:
                        messages.success(request, 'Judge-participant assignment deleted')
                    else:
                        messages.error(request, 'Judge-participant assignment not found')
                except Exception as e:
                    messages.error(request, f'Error deleting judge-participant assignment: {str(e)}')
            
            else:
                # Create new judge assignment
                try:
                    # Handle judge_id conversion - try both integer and ObjectId
                    judge_id_str = request.POST.get('judge_id')
                    if not judge_id_str or judge_id_str.strip() == '':
                        messages.error(request, 'Judge ID is required')
                        return redirect('assign_judge_dedicated')
                    
                    try:
                        judge_id = int(judge_id_str)
                    except ValueError:
                        # If it's not an integer, it might be a MongoDB ObjectId
                        try:
                            from bson import ObjectId
                            judge_id = ObjectId(judge_id_str)
                        except:
                            messages.error(request, f'Invalid judge ID format: "{judge_id_str}"')
                            return redirect('assign_judge_dedicated')
                    
                    # Check if it's team assignment
                    if 'team_id' in request.POST:
                        team_id = request.POST.get('team_id')
                        
                        # Validation: Check if team already has a judge assigned
                        existing_team_judge = db.judge_teams.find_one({'team_id': team_id})
                        if existing_team_judge:
                            existing_judge_id = existing_team_judge.get('judge_id')
                            # Get judge details for error message
                            existing_judge = db.judges.find_one({'id': existing_judge_id}) or db.judges.find_one({'_id': existing_judge_id})
                            judge_name = f"{existing_judge.get('fname', '')} {existing_judge.get('lname', '')}" if existing_judge else f"Judge {existing_judge_id}"
                            messages.error(request, f'Team {team_id} is already assigned to {judge_name}. Each team can only have one judge.')
                            return redirect('assign_judge_dedicated')
                        
                        # Get next judge_team ID
                        last_assignment = db.judge_teams.find().sort('id', -1).limit(1)
                        next_id = 1
                        if last_assignment.count() > 0:
                            next_id = last_assignment[0]['id'] + 1
                        
                        # Create judge-team assignment document
                        assignment_doc = {
                            'id': next_id,
                            'judge_id': judge_id,
                            'team_id': team_id
                        }
                        
                        # Insert into MongoDB
                        db.judge_teams.insert_one(assignment_doc)
                        messages.success(request, f'Judge {judge_id} assigned to team {team_id}')
                    
                    # Check if it's participant assignment
                    elif 'participant_id' in request.POST:
                        # Handle participant_id conversion - try both integer and ObjectId
                        participant_id_str = request.POST.get('participant_id')
                        
                        # Debug: Log what we received
                        print(f"DEBUG: Received participant_id_str: '{participant_id_str}'")
                        print(f"DEBUG: participant_id_str type: {type(participant_id_str)}")
                        print(f"DEBUG: participant_id_str is None: {participant_id_str is None}")
                        print(f"DEBUG: participant_id_str == '': {participant_id_str == ''}")
                        
                        if not participant_id_str or participant_id_str.strip() == '':
                            messages.error(request, f'Participant ID is required. Received: "{participant_id_str}"')
                            return redirect('assign_judge_dedicated')
                        
                        try:
                            participant_id = int(participant_id_str)
                        except ValueError:
                            # If it's not an integer, it might be a MongoDB ObjectId
                            try:
                                from bson import ObjectId
                                participant_id = ObjectId(participant_id_str)
                            except:
                                messages.error(request, f'Invalid participant ID format: "{participant_id_str}"')
                                return redirect('assign_judge_dedicated')
                        
                        # Get next judge_participant ID
                        last_assignment = db.judge_participant.find().sort('id', -1).limit(1)
                        next_id = 1
                        if last_assignment.count() > 0:
                            next_id = last_assignment[0]['id'] + 1
                        
                        # Validation: Check if participant already has a judge assigned
                        existing_participant_judge = db.judge_participant.find_one({'participant_id': participant_id})
                        if existing_participant_judge:
                            existing_judge_id = existing_participant_judge.get('judge_id')
                            # Get judge details for error message
                            existing_judge = db.judges.find_one({'id': existing_judge_id}) or db.judges.find_one({'_id': existing_judge_id})
                            judge_name = f"{existing_judge.get('fname', '')} {existing_judge.get('lname', '')}" if existing_judge else f"Judge {existing_judge_id}"
                            messages.error(request, f'Participant {participant_id} is already assigned to {judge_name}. Each participant can only have one judge.')
                            return redirect('assign_judge_dedicated')
                        
                        # Create judge-participant assignment document
                        assignment_doc = {
                            'id': next_id,
                            'judge_id': judge_id,
                            'participant_id': participant_id,
                            'event_id': selected_event_id
                        }
                        
                        # Insert into MongoDB
                        db.judge_participant.insert_one(assignment_doc)
                        messages.success(request, f'Judge {judge_id} assigned to participant {participant_id}')
                        
                except Exception as e:
                    messages.error(request, f'Error assigning judge: {str(e)}')
        
        # Fetch judges, teams, and participants
        judges = list(db.judges.find())
        teams = list(db.teams.find())
        participants = list(db.participants.find())
        
        # Ensure judges have 'id' fields (must be done before filtering)
        # Priority: use existing 'id' field, then 'user_id', then '_id'
        for judge in judges:
            # Check if judge has an 'id' field, if not use 'user_id' or '_id'
            if 'id' not in judge or judge.get('id') is None or judge.get('id') == '':
                # First try user_id (integer, consistent with Django user.id)
                user_id = judge.get('user_id')
                if user_id:
                    judge['id'] = user_id
                else:
                    # Fallback to MongoDB _id
                    from bson import ObjectId
                    mongo_id = judge.get('_id')
                    if mongo_id:
                        # Convert ObjectId to string for consistency
                        if isinstance(mongo_id, ObjectId):
                            judge['id'] = str(mongo_id)
                        elif isinstance(mongo_id, int):
                            judge['id'] = mongo_id
                        else:
                            judge['id'] = str(mongo_id)
                    else:
                        # Last resort: generate a temporary id
                        judge['id'] = str(id(judge))
        
        # Ensure participants have 'id' fields (must be done before filtering)
        for participant in participants:
            if 'id' not in participant or participant['id'] is None:
                # Use 'id' field if available, otherwise use '_id' converted to string
                participant['id'] = participant.get('id') or str(participant.get('_id', ''))
        
        # Track existing assignments
        assigned_teams = set()  # Teams that already have a judge assigned
        assigned_participants = set()  # Participants that already have a judge assigned
        
        # Get teams that already have judges assigned
        for assignment in db.judge_teams.find():
            team_id = assignment.get('team_id')
            if team_id:
                # Verify the team belongs to this event
                team = db.teams.find_one({'team_id': team_id})
                if team and team.get('event_id') == selected_event_id:
                    assigned_teams.add(team_id)
        
        # Get participants that already have judges assigned
        for assignment in db.judge_participant.find({'event_id': selected_event_id}):
            participant_id = assignment.get('participant_id')
            if participant_id:
                # Normalize participant_id for comparison
                if isinstance(participant_id, int):
                    assigned_participants.add(participant_id)
                else:
                    # Convert ObjectId to string for comparison
                    assigned_participants.add(str(participant_id))
        
        # Debug: Check judge data structure
        print(f"DEBUG: Event name for filtering: '{selected_event['ename']}'")
        print(f"DEBUG: Sample judge structure: {judges[0] if judges else 'No judges found'}")
        if judges:
            print(f"DEBUG: First judge ename: '{judges[0].get('ename')}'")
            print(f"DEBUG: First judge id: '{judges[0].get('id')}'")
            print(f"DEBUG: First judge _id: '{judges[0].get('_id')}'")
        
        # Filter judges for team assignment - show all judges for this event
        available_judges_for_team = []
        seen_judge_ids = set()
        for judge in judges:
            judge_ename = judge.get('ename', '').strip()
            event_ename = selected_event.get('ename', '').strip()
            judge_id = judge.get('id')
            
            # Debug each judge
            print(f"DEBUG: Judge {judge.get('fname', 'Unknown')} - ename: '{judge_ename}' == event: '{event_ename}'? {judge_ename == event_ename}, id: {judge_id}")
            
            # Match by event name (case-insensitive comparison)
            if judge_ename and event_ename and judge_ename.lower() == event_ename.lower():
                # Ensure judge has a valid id
                if not judge_id or judge_id == '':
                    # Re-assign id if missing
                    mongo_id = judge.get('_id')
                    if mongo_id:
                        from bson import ObjectId
                        judge_id = str(mongo_id) if isinstance(mongo_id, ObjectId) else mongo_id
                        judge['id'] = judge_id
                    else:
                        judge_id = judge.get('user_id')
                        if judge_id:
                            judge['id'] = judge_id
                
                if judge_id and str(judge_id) not in [str(x) for x in seen_judge_ids]:
                    seen_judge_ids.add(judge_id)
                    available_judges_for_team.append(judge)
                    print(f"DEBUG: Added judge {judge.get('fname')} (id: {judge_id}) to available_judges_for_team")
            else:
                print(f"DEBUG: Judge {judge.get('fname')} ename mismatch: '{judge_ename}' != '{event_ename}'")
        
        # Filter judges for participant assignment - show all judges for this event
        available_judges_for_participant = []
        seen_judge_ids_participant = set()
        for judge in judges:
            judge_ename = judge.get('ename', '').strip()
            event_ename = selected_event.get('ename', '').strip()
            judge_id = judge.get('id')
            
            # Match by event name (case-insensitive comparison)
            if judge_ename and event_ename and judge_ename.lower() == event_ename.lower():
                # Ensure judge has a valid id
                if not judge_id or judge_id == '':
                    # Re-assign id if missing
                    mongo_id = judge.get('_id')
                    if mongo_id:
                        from bson import ObjectId
                        judge_id = str(mongo_id) if isinstance(mongo_id, ObjectId) else mongo_id
                        judge['id'] = judge_id
                    else:
                        judge_id = judge.get('user_id')
                        if judge_id:
                            judge['id'] = judge_id
                
                if judge_id and str(judge_id) not in [str(x) for x in seen_judge_ids_participant]:
                    seen_judge_ids_participant.add(judge_id)
                    available_judges_for_participant.append(judge)
        
        # Filter teams for judge assignment - show teams for this event that don't have a judge assigned
        available_teams_for_judge = []
        for team in teams:
            if team.get('event_id') == selected_event_id:
                team_id = team.get('team_id')
                if team_id and team_id not in assigned_teams:
                    available_teams_for_judge.append(team)
        
        # Filter participants for judge assignment - show participants for this event that don't have a judge assigned
        available_participants_for_judge = []
        event_participants = [p for p in participants if p.get('ename') == selected_event['ename']]
        for participant in event_participants:
            participant_id = participant.get('id')
            if participant_id:
                # Normalize for comparison
                participant_id_str = str(participant_id)
                participant_id_int = None
                try:
                    participant_id_int = int(participant_id)
                except (ValueError, TypeError):
                    pass
                
                # Check if this participant is already assigned
                is_assigned = (
                    participant_id_str in assigned_participants or
                    (participant_id_int is not None and participant_id_int in assigned_participants)
                )
                
                if not is_assigned:
                    available_participants_for_judge.append(participant)
        
        # Debug: Log data being passed to template
        event_participants = [p for p in participants if p.get('ename') == selected_event['ename']]
        print(f"DEBUG: Total judges: {len(judges)}")
        print(f"DEBUG: Available judges for team: {len(available_judges_for_team)}")
        print(f"DEBUG: Available judges for participant: {len(available_judges_for_participant)}")
        print(f"DEBUG: Total teams: {len(teams)}")
        print(f"DEBUG: Available teams for judge: {len(available_teams_for_judge)}")
        print(f"DEBUG: Total participants: {len(participants)}")
        print(f"DEBUG: Participants for event '{selected_event['ename']}': {len(event_participants)}")
        print(f"DEBUG: Available participants for judge: {len(available_participants_for_judge)}")
        if available_judges_for_team:
            print(f"DEBUG: Sample judge: {available_judges_for_team[0].get('fname')} - ID: {available_judges_for_team[0].get('id')}")
        if available_teams_for_judge:
            print(f"DEBUG: Sample team: {available_teams_for_judge[0].get('team_name')} - ID: {available_teams_for_judge[0].get('team_id')}")
        if available_participants_for_judge:
            print(f"DEBUG: Sample participant: {available_participants_for_judge[0].get('fname')} - ID: {available_participants_for_judge[0].get('id')}")
        
        # Fetch existing judge assignments for this event
        judge_team_assignments = []
        judge_participant_assignments = []
        
        # Get judge-team assignments
        for assignment in db.judge_teams.find():
            # Get judge details - try both integer and ObjectId queries
            judge = None
            judge_id = assignment.get('judge_id')
            if isinstance(judge_id, int):
                judge = db.judges.find_one({'id': judge_id})
            else:
                # Try MongoDB _id field
                judge = db.judges.find_one({'_id': judge_id})
            
            team = db.teams.find_one({'team_id': assignment.get('team_id')})
            
            if judge and team and judge.get('ename') == selected_event['ename'] and team.get('event_id') == selected_event_id:
                judge_team_assignments.append({
                    'judge': judge,
                    'team': team
                })
        
        # Get judge-participant assignments
        for assignment in db.judge_participant.find({'event_id': selected_event_id}):
            # Get judge details - try both integer and ObjectId queries
            judge = None
            judge_id = assignment.get('judge_id')
            if isinstance(judge_id, int):
                judge = db.judges.find_one({'id': judge_id})
            else:
                # Try MongoDB _id field
                judge = db.judges.find_one({'_id': judge_id})
            
            # Get participant details - try both integer and ObjectId queries
            participant = None
            participant_id = assignment.get('participant_id')
            if isinstance(participant_id, int):
                participant = db.participants.find_one({'id': participant_id})
            else:
                # Try MongoDB _id field
                participant = db.participants.find_one({'_id': participant_id})
            
            if judge and participant and judge.get('ename') == selected_event['ename'] and participant.get('ename') == selected_event['ename']:
                judge_participant_assignments.append({
                    'judge': judge,
                    'participant': participant
                })
        
        # Filter participants for this event
        event_participants = [p for p in participants if p.get('ename') == selected_event['ename']]
        
        context = {
            'selected_event': selected_event,
            'judges': judges,
            'teams': teams,
            'participants': participants,
            'event_participants': event_participants,
            'judge_team_assignments': judge_team_assignments,
            'judge_participant_assignments': judge_participant_assignments,
            # Filtered lists for dropdowns
            'available_judges_for_team': available_judges_for_team,
            'available_judges_for_participant': available_judges_for_participant,
            'available_teams_for_judge': available_teams_for_judge,
            'available_participants_for_judge': available_participants_for_judge,
        }
        
        return render(request, 'events/assign_judge_dedicated.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading judge assignment page: {str(e)}')
    return redirect('organiser_home_page')


def manage_performances_dedicated(request):
    """Dedicated page for managing performances"""
    if not request.session.get("is_organiser", False):
        return redirect("organiser_login")
    
    # Get selected event from session
    selected_event_id = request.session.get('selected_event_id')
    if not selected_event_id:
        messages.error(request, 'No event selected. Please create a review request first.')
        return redirect('organiser_home_page')
    
    try:
        # Get the selected event
        selected_event = db.events.find_one({'id': selected_event_id})
        if not selected_event:
            messages.error(request, 'Selected event not found.')
            return redirect('organiser_home_page')
        
        # Handle POST requests
        if request.method == 'POST':
            action = request.POST.get('action')
            
            if action == 'delete_performance':
                performance_id = int(request.POST.get('performance_id'))
                result = db.performances.delete_one({'id': performance_id})
                if result.deleted_count > 0:
                    messages.success(request, 'Performance deleted')
                else:
                    messages.error(request, 'Performance not found')
            else:
                # Create new performance
                try:
                    participant_id_str = request.POST.get('participant_id')
                    equipment_id_str = request.POST.get('equipment_id')
                    
                    # Validate required fields
                    if not participant_id_str or participant_id_str.strip() == '':
                        messages.error(request, 'Participant ID is required')
                        return redirect('manage_performances_dedicated')
                    
                    if not equipment_id_str or equipment_id_str.strip() == '':
                        messages.error(request, 'Equipment ID is required')
                        return redirect('manage_performances_dedicated')
                    
                    # Try to convert to integers with better error handling
                    try:
                        participant_id = int(participant_id_str)
                    except ValueError:
                        # If it's not an integer, it might be a MongoDB ObjectId
                        try:
                            from bson import ObjectId
                            participant_id = ObjectId(participant_id_str)
                        except:
                            messages.error(request, f'Invalid participant ID format: "{participant_id_str}"')
                            return redirect('manage_performances_dedicated')
                    
                    try:
                        equipment_id = int(equipment_id_str)
                    except ValueError:
                        # If it's not an integer, it might be a MongoDB ObjectId
                        try:
                            from bson import ObjectId
                            equipment_id = ObjectId(equipment_id_str)
                        except:
                            messages.error(request, f'Invalid equipment ID format: "{equipment_id_str}"')
                            return redirect('manage_performances_dedicated')
                    
                    starttime = request.POST.get('starttime')
                    endtime = request.POST.get('endtime')
                    pdescription = request.POST.get('pdescription', '')
                    genre = request.POST.get('genre')
                    
                    # Get next performance ID
                    last_performance = db.performances.find().sort('id', -1).limit(1)
                    next_id = 1
                    if last_performance.count() > 0:
                        next_id = last_performance[0]['id'] + 1
                    
                    # Create performance document
                    performance_doc = {
                        'id': next_id,
                        'participant_id': participant_id,
                        'starttime': starttime,
                        'endtime': endtime,
                        'pdescription': pdescription,
                        'genre': genre,
                        'equipment_id': equipment_id,
                        'status': 'Scheduled'
                    }
                    
                    # Insert into MongoDB
                    db.performances.insert_one(performance_doc)
                    
                    messages.success(request, f'Performance created for participant {participant_id}')
                    
                except ValueError as e:
                    messages.error(request, f'Invalid ID format: {str(e)}')
                except Exception as e:
                    messages.error(request, f'Error creating performance: {str(e)}')
        
        # Fetch participants and equipment
        participants = list(db.participants.find())
        equipment = list(db.equipment.find())
        
        # Ensure participants have 'id' fields
        for participant in participants:
            if 'id' not in participant or participant['id'] is None:
                participant['id'] = str(participant.get('_id', ''))
        
        # Ensure equipment have 'id' fields
        for item in equipment:
            if 'id' not in item or item['id'] is None:
                item['id'] = str(item.get('_id', ''))
        
        # Fetch existing performances for this event
        performances = []
        
        for performance in db.performances.find():
            # Get participant details - try both integer and ObjectId queries
            participant = None
            participant_id = performance.get('participant_id')
            if isinstance(participant_id, int):
                participant = db.participants.find_one({'id': participant_id})
            else:
                # Try MongoDB _id field
                participant = db.participants.find_one({'_id': participant_id})
            
            # Get equipment details - try both integer and ObjectId queries
            equipment_item = None
            equipment_id = performance.get('equipment_id')
            if isinstance(equipment_id, int):
                equipment_item = db.equipment.find_one({'id': equipment_id})
            else:
                # Try MongoDB _id field
                equipment_item = db.equipment.find_one({'_id': equipment_id})
            
            if participant and equipment_item and participant.get('ename') == selected_event['ename']:
                performance_with_details = performance.copy()
                performance_with_details['participant'] = participant
                performance_with_details['equipment'] = equipment_item
                # Ensure performance has an 'id' field (use custom id or MongoDB _id)
                if 'id' not in performance_with_details or performance_with_details['id'] is None:
                    performance_with_details['id'] = str(performance_with_details.get('_id', ''))
                
                performances.append(performance_with_details)
        
        context = {
            'selected_event': selected_event,
            'participants': participants,
            'equipment': equipment,
            'performances': performances
        }
        
        return render(request, 'events/manage_performances_dedicated.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading performances page: {str(e)}')
    return redirect('organiser_home_page')


def create_performance(request):
    """Create a new performance"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            participant_id_str = request.POST.get('participant_id')
            equipment_id_str = request.POST.get('equipment_id')
            
            # Validate required fields
            if not participant_id_str or participant_id_str.strip() == '':
                messages.error(request, 'Participant ID is required')
                return redirect('organiser_home_page')
            
            if not equipment_id_str or equipment_id_str.strip() == '':
                messages.error(request, 'Equipment ID is required')
                return redirect('organiser_home_page')
            
            # Try to convert to integers with better error handling
            try:
                participant_id = int(participant_id_str)
            except ValueError:
                # If it's not an integer, it might be a MongoDB ObjectId
                try:
                    from bson import ObjectId
                    participant_id = ObjectId(participant_id_str)
                except:
                    messages.error(request, f'Invalid participant ID format: "{participant_id_str}"')
                    return redirect('organiser_home_page')
            
            try:
                equipment_id = int(equipment_id_str)
            except ValueError:
                # If it's not an integer, it might be a MongoDB ObjectId
                try:
                    from bson import ObjectId
                    equipment_id = ObjectId(equipment_id_str)
                except:
                    messages.error(request, f'Invalid equipment ID format: "{equipment_id_str}"')
                    return redirect('organiser_home_page')
            starttime_str = request.POST.get('starttime')
            endtime_str = request.POST.get('endtime')
            pdescription = request.POST.get('pdescription', '')
            genre = request.POST.get('genre')
            ename = request.POST.get('ename')
            status = request.POST.get('status', 'scheduled')
            
            # Convert datetime strings to datetime objects
            starttime = datetime.datetime.fromisoformat(starttime_str.replace('T', ' '))
            endtime = datetime.datetime.fromisoformat(endtime_str.replace('T', ' '))
            
            # Get next performance ID
            last_performance = db.performances.find().sort('id', -1).limit(1)
            next_id = 1
            if last_performance.count() > 0:
                next_id = last_performance[0]['id'] + 1
            
            # Create performance document
            performance_doc = {
                'id': next_id,
                'starttime': starttime,
                'endtime': endtime,
                'pdescription': pdescription,
                'genre': genre,
                'status': status,
                'participant': participant_id,
                'equipment': equipment_id,
                'ename': ename
            }
            
            # Insert into MongoDB
            db.performances.insert_one(performance_doc)
            
            messages.success(request, f'Performance scheduled for participant {participant_id}')
            return redirect('organiser_home_page')
            
        except ValueError as e:
            messages.error(request, f'Invalid ID format: {str(e)}')
        except Exception as e:
            messages.error(request, f'Error creating performance: {str(e)}')
    
    return redirect('organiser_home_page')

def request_event_confirmation(request):
    """Request authority confirmation for event details"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            event_id = int(request.POST.get('event_id'))
            confirmation_notes = request.POST.get('confirmation_notes', '')
            
            # Update event status to pending confirmation
            result = db.events.update_one(
                {'id': event_id},
                {'$set': {
                    'status': 'pending_confirmation',
                    'confirmation_notes': confirmation_notes,
                    'confirmation_requested_by': request.session.get('organiser_id'),
                    'confirmation_requested_at': datetime.datetime.now()
                }}
            )
            
            if result.modified_count > 0:
                messages.success(request, f'Confirmation requested for event {event_id}')
            else:
                messages.error(request, 'Event not found or no changes made')
                
        except Exception as e:
            messages.error(request, f'Error requesting confirmation: {str(e)}')
    
    return redirect('organiser_home_page')

# ==================== VIEW DATA VIEWS ====================

def view_events(request):
    """View all events"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    events = []
    if db is not None:
        try:
            events = list(db.events.find())
        except Exception as e:
            messages.error(request, f'Could not fetch events from database: {str(e)}')
    else:
        messages.error(request, 'MongoDB is not available. Please start MongoDB service.')
    
    return render(request, 'events/view_events.html', {'events': events})

def view_participants(request):
    """View all participants"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    participants = list(db.participants.find())
    return render(request, 'events/view_participants.html', {'participants': participants})

def view_volunteers(request):
    """View all volunteers"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    volunteers = list(db.volunteers.find())
    return render(request, 'events/view_volunteers.html', {'volunteers': volunteers})

def view_judges(request):
    """View all judges"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    judges = list(db.judges.find())
    return render(request, 'events/view_judges.html', {'judges': judges})

def view_teams(request):
    """View all teams"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    teams = list(db.teams.find())
    return render(request, 'events/view_teams.html', {'teams': teams})

def view_sponsors(request):
    """View all sponsors"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    sponsors = list(db.sponsors.find())
    return render(request, 'events/view_sponsors.html', {'sponsors': sponsors})

def view_equipment(request):
    """View all equipment"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    equipment = list(db.equipment.find())
    return render(request, 'events/view_equipment.html', {'equipment': equipment})

def view_venues(request):
    """View all venues"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    venues = list(db.venues.find())
    return render(request, 'events/view_venues.html', {'venues': venues})

# -------------------------
# Authority Actions
# -------------------------
def approve_request(request):
    """Approve a plan request"""
    if not request.session.get('is_authority', False):
        return redirect('authority_login')
    
    if request.method == 'POST':
        try:
            request_id = request.POST.get('request_id')
            if not request_id:
                messages.error(request, 'Request ID is required.')
                return redirect('authority_home_page')
            
            from bson import ObjectId
            request_object_id = ObjectId(request_id)
            
            # First, get the plan request to extract event information
            plan_request = db.plan_requests_by_organiser.find_one({'_id': request_object_id})
            if not plan_request:
                messages.error(request, 'Request not found.')
                return redirect('authority_home_page')
            
            # Update the request status to APPROVED
            result = db.plan_requests_by_organiser.update_one(
                {'_id': request_object_id},
                {'$set': {
                    'status': 'APPROVED',
                    'approved_by': request.session.get('authority_id'),
                    'approved_at': datetime.datetime.now(),
                    'approval_notes': request.POST.get('approval_notes', '')
                }}
            )
            
            if result.modified_count > 0:
                # Also update the event status to "approved" in the events collection
                event_id = plan_request.get('event', {}).get('id')
                if event_id:
                    event_result = db.events.update_one(
                        {'id': event_id},
                        {'$set': {'status': 'approved'}}
                    )
                    if event_result.modified_count > 0:
                        messages.success(request, f'Request approved successfully and event status updated.')
                    else:
                        messages.success(request, 'Request approved successfully.')
                else:
                    messages.success(request, 'Request approved successfully.')
            else:
                messages.error(request, 'Request not found or could not be approved.')
                
        except Exception as e:
            messages.error(request, f'Error approving request: {str(e)}')
    
    return redirect('authority_home_page')

def reject_request(request):
    """Reject a plan request"""
    if not request.session.get('is_authority', False):
        return redirect('authority_login')
    
    if request.method == 'POST':
        try:
            request_id = request.POST.get('request_id')
            if not request_id:
                messages.error(request, 'Request ID is required.')
                return redirect('authority_home_page')
            
            from bson import ObjectId
            request_object_id = ObjectId(request_id)
            
            # Update the request status to REJECTED
            result = db.plan_requests_by_organiser.update_one(
                {'_id': request_object_id},
                {'$set': {
                    'status': 'REJECTED',
                    'rejected_by': request.session.get('authority_id'),
                    'rejected_at': datetime.datetime.now(),
                    'rejection_notes': request.POST.get('rejection_notes', '')
                }}
            )
            
            if result.modified_count > 0:
                messages.success(request, 'Request rejected successfully.')
            else:
                messages.error(request, 'Request not found or could not be rejected.')
                
        except Exception as e:
            messages.error(request, f'Error rejecting request: {str(e)}')
    
    return redirect('authority_home_page')

# -------------------------
# Request Management
# -------------------------
def view_request_details(request, request_id):
    """View detailed information about a specific plan request"""
    # Allow both organiser and authority access
    if not (request.session.get('is_organiser', False) or request.session.get('is_authority', False)):
        return redirect('login_view')
    
    if not db:
        messages.error(request, 'Database connection unavailable.')
        # Redirect based on user type
        if request.session.get('is_organiser', False):
            return redirect('organiser_home_page')
        else:
            return redirect('authority_home_page')
    
    try:
        from bson import ObjectId
        # Convert string ID to ObjectId for MongoDB query
        request_object_id = ObjectId(request_id)
        
        # Find the specific request
        plan_request = db.plan_requests_by_organiser.find_one({'_id': request_object_id})
        
        if not plan_request:
            messages.error(request, 'Request not found.')
            return redirect('organiser_home_page')
        
        # Convert ObjectId to string for template compatibility
        plan_request['request_id'] = str(plan_request['_id'])
        
        context = {
            'plan_request': plan_request,
            'organiser': {
                'fname': request.session.get('organiser_fname', ''),
                'lname': request.session.get('organiser_lname', ''),
            },
            'authority': {
                'fname': request.session.get('authority_fname', ''),
                'lname': request.session.get('authority_lname', ''),
            },
            'is_organiser': request.session.get('is_organiser', False),
            'is_authority': request.session.get('is_authority', False),
        }
        
        return render(request, 'events/view_request_details.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading request details: {str(e)}')
        # Redirect based on user type
        if request.session.get('is_organiser', False):
            return redirect('organiser_home_page')
        else:
            return redirect('authority_home_page')

def delete_request(request):
    """Delete a plan request"""
    if not request.session.get('is_organiser', False):
        return redirect('organiser_login')
    
    if request.method == 'POST':
        try:
            request_id = request.POST.get('request_id')
            if not request_id:
                messages.error(request, 'Request ID is required.')
                return redirect('organiser_home_page')
            
            from bson import ObjectId
            request_object_id = ObjectId(request_id)
            
            # Delete the request
            result = db.plan_requests_by_organiser.delete_one({'_id': request_object_id})
            
            if result.deleted_count > 0:
                messages.success(request, 'Request deleted successfully.')
            else:
                messages.error(request, 'Request not found or could not be deleted.')
                
        except Exception as e:
            messages.error(request, f'Error deleting request: {str(e)}')
    
    return redirect('organiser_home_page')

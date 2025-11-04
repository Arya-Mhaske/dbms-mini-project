from django.db import models
from django.contrib.auth.models import User

# Create your models here.

# Use Django's built-in User model instead of creating a custom one
# Django's User model already provides:
# - username, password (hashed), email, first_name, last_name
# - is_active, is_staff, is_superuser, date_joined
# - Proper authentication and permissions

class Participant(models.Model):
    """Local Django model for participants - mirrors MongoDB participants collection"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    regno = models.CharField(max_length=10, unique=True)
    fname = models.CharField(max_length=100)
    lname = models.CharField(max_length=100)
    college_name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    year = models.IntegerField()
    dateofbirth = models.DateTimeField()
    ename = models.CharField(max_length=100)  # Event name
    team_id = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.regno} - {self.fname} {self.lname}"

class Volunteer(models.Model):
    """Local Django model for volunteers - mirrors MongoDB volunteers collection"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    regno = models.CharField(max_length=10, unique=True)
    fname = models.CharField(max_length=100)
    lname = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    assigned_to_team = models.CharField(max_length=20, blank=True, null=True)
    assigned_to_judge = models.IntegerField(blank=True, null=True)
    department = models.CharField(max_length=100)
    academic_year = models.IntegerField()
    rollno = models.CharField(max_length=20)
    college_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.regno} - {self.fname} {self.lname}"

class Judge(models.Model):
    """Local Django model for judges - mirrors MongoDB judges collection"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    regno = models.CharField(max_length=10, unique=True)
    fname = models.CharField(max_length=100)
    lname = models.CharField(max_length=100)
    ename = models.CharField(max_length=100)  # Event name
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.regno} - {self.fname} {self.lname}"

class Team(models.Model):
    """Local Django model for teams - mirrors MongoDB teams collection"""
    team_id = models.CharField(max_length=20, unique=True)
    team_name = models.CharField(max_length=100)
    team_lead_participant_regno = models.CharField(max_length=10)
    event_id = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.team_id} - {self.team_name}"

class Event(models.Model):
    """Local Django model for events - mirrors MongoDB events collection"""
    event_id = models.IntegerField(unique=True)  # MongoDB id
    ename = models.CharField(max_length=100)
    edescription = models.TextField()
    startdate = models.DateTimeField()
    enddate = models.DateTimeField()
    status = models.CharField(max_length=50)
    venue_id = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.event_id} - {self.ename}"

class Venue(models.Model):
    """Local Django model for venues - mirrors MongoDB venues collection"""
    venue_id = models.IntegerField(unique=True)  # MongoDB id
    capacity = models.IntegerField()
    address = models.CharField(max_length=200)
    availability = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.venue_id} - {self.address}"

class Sponsor(models.Model):
    """Local Django model for sponsors - mirrors MongoDB sponsors collection"""
    sponsor_id = models.IntegerField(unique=True)  # MongoDB id
    cname = models.CharField(max_length=100)
    sponsor_title = models.CharField(max_length=100)
    ename = models.CharField(max_length=100)  # Event name
    college_name = models.CharField(max_length=100)
    sponsorship_kind = models.CharField(max_length=100)
    payment_status = models.CharField(max_length=50)
    tier_id = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.sponsor_id} - {self.cname}"

class SponsorTier(models.Model):
    """Local Django model for sponsor tiers - mirrors MongoDB sponsor_tiers collection"""
    tier_id = models.IntegerField(unique=True)  # MongoDB id
    tier_name = models.CharField(max_length=100)
    benefits = models.JSONField(default=list)
    provisions = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.tier_id} - {self.tier_name}"

class Performance(models.Model):
    """Local Django model for performances - mirrors MongoDB performances collection"""
    performance_id = models.IntegerField(unique=True)  # MongoDB id
    starttime = models.DateTimeField()
    endtime = models.DateTimeField()
    pdescription = models.TextField()
    genre = models.CharField(max_length=100)
    status = models.CharField(max_length=50)
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE)
    equipment_id = models.IntegerField()
    ename = models.CharField(max_length=100)  # Event name
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.performance_id} - {self.participant.fname} {self.participant.lname}"

class Equipment(models.Model):
    """Local Django model for equipment - mirrors MongoDB equipment collection"""
    equipment_id = models.IntegerField(unique=True)  # MongoDB id
    name = models.CharField(max_length=100)
    logistic_notes = models.TextField()
    location = models.CharField(max_length=100)
    fragility = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.equipment_id} - {self.name}"

class EventBudget(models.Model):
    """Local Django model for event budgets - mirrors MongoDB event_budgets collection"""
    budget_id = models.IntegerField(unique=True)  # MongoDB id
    allotted_amount = models.DecimalField(max_digits=10, decimal_places=2)
    organiser_id = models.IntegerField()
    ename = models.CharField(max_length=100)  # Event name
    sponsor_id = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.budget_id} - {self.allotted_amount}"

class Organiser(models.Model):
    """Local Django model for organisers - mirrors MongoDB organisers collection"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    organiser_id = models.IntegerField(unique=True)  # MongoDB id
    fname = models.CharField(max_length=100)
    lname = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    college_name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.organiser_id} - {self.fname} {self.lname}"

# Join Tables
class JudgeTeam(models.Model):
    """Local Django model for judge-teams relationship - mirrors MongoDB judge_teams collection"""
    judge = models.ForeignKey(Judge, on_delete=models.CASCADE)
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['judge', 'team']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.judge.regno} - {self.team.team_name}"

class EventSponsor(models.Model):
    """Local Django model for event-sponsors relationship - mirrors MongoDB event_sponsors collection"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    sponsor = models.ForeignKey(Sponsor, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['event', 'sponsor']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.event.ename} - {self.sponsor.cname}"

class EventEquipment(models.Model):
    """Local Django model for event-equipment relationship - mirrors MongoDB event_equipment collection"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['event', 'equipment']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.event.ename} - {self.equipment.name}"
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import (
    Participant, Volunteer, Judge, Team, Event, Venue, Sponsor, SponsorTier,
    Performance, Equipment, EventBudget, Organiser, JudgeTeam, EventSponsor, EventEquipment
)

# Register your models here.

@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ['regno', 'fname', 'lname', 'college_name', 'department', 'year', 'ename', 'team_id', 'created_at']
    list_filter = ['college_name', 'department', 'year', 'ename', 'created_at']
    search_fields = ['regno', 'fname', 'lname', 'college_name', 'department']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(Volunteer)
class VolunteerAdmin(admin.ModelAdmin):
    list_display = ['regno', 'fname', 'lname', 'role', 'department', 'academic_year', 'college_name', 'created_at']
    list_filter = ['role', 'department', 'academic_year', 'college_name', 'created_at']
    search_fields = ['regno', 'fname', 'lname', 'role', 'college_name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(Judge)
class JudgeAdmin(admin.ModelAdmin):
    list_display = ['regno', 'fname', 'lname', 'ename', 'created_at']
    list_filter = ['ename', 'created_at']
    search_fields = ['regno', 'fname', 'lname', 'ename']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['team_id', 'team_name', 'team_lead_participant_regno', 'event_id', 'created_at']
    list_filter = ['event_id', 'created_at']
    search_fields = ['team_id', 'team_name', 'team_lead_participant_regno']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['event_id', 'ename', 'startdate', 'enddate', 'status', 'venue_id', 'created_at']
    list_filter = ['status', 'venue_id', 'created_at']
    search_fields = ['ename', 'edescription']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ['venue_id', 'address', 'capacity', 'availability', 'created_at']
    list_filter = ['availability', 'created_at']
    search_fields = ['address']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(Sponsor)
class SponsorAdmin(admin.ModelAdmin):
    list_display = ['sponsor_id', 'cname', 'sponsor_title', 'ename', 'sponsorship_kind', 'payment_status', 'created_at']
    list_filter = ['sponsorship_kind', 'payment_status', 'ename', 'created_at']
    search_fields = ['cname', 'sponsor_title', 'college_name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(SponsorTier)
class SponsorTierAdmin(admin.ModelAdmin):
    list_display = ['tier_id', 'tier_name', 'created_at']
    list_filter = ['created_at']
    search_fields = ['tier_name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(Performance)
class PerformanceAdmin(admin.ModelAdmin):
    list_display = ['performance_id', 'participant', 'ename', 'genre', 'status', 'starttime', 'endtime', 'created_at']
    list_filter = ['genre', 'status', 'ename', 'created_at']
    search_fields = ['participant__fname', 'participant__lname', 'pdescription']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ['equipment_id', 'name', 'location', 'fragility', 'created_at']
    list_filter = ['fragility', 'location', 'created_at']
    search_fields = ['name', 'logistic_notes']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(EventBudget)
class EventBudgetAdmin(admin.ModelAdmin):
    list_display = ['budget_id', 'allotted_amount', 'ename', 'organiser_id', 'sponsor_id', 'created_at']
    list_filter = ['ename', 'created_at']
    search_fields = ['ename']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(Organiser)
class OrganiserAdmin(admin.ModelAdmin):
    list_display = ['organiser_id', 'fname', 'lname', 'designation', 'college_name', 'department', 'created_at']
    list_filter = ['designation', 'college_name', 'department', 'created_at']
    search_fields = ['fname', 'lname', 'designation', 'college_name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

# Join Tables
@admin.register(JudgeTeam)
class JudgeTeamAdmin(admin.ModelAdmin):
    list_display = ['judge', 'team', 'created_at']
    list_filter = ['created_at']
    search_fields = ['judge__fname', 'judge__lname', 'team__team_name']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

@admin.register(EventSponsor)
class EventSponsorAdmin(admin.ModelAdmin):
    list_display = ['event', 'sponsor', 'created_at']
    list_filter = ['created_at']
    search_fields = ['event__ename', 'sponsor__cname']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

@admin.register(EventEquipment)
class EventEquipmentAdmin(admin.ModelAdmin):
    list_display = ['event', 'equipment', 'created_at']
    list_filter = ['created_at']
    search_fields = ['event__ename', 'equipment__name']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

# Customize User admin to show related objects
class ParticipantInline(admin.StackedInline):
    model = Participant
    can_delete = False
    verbose_name_plural = 'Participant Profile'

class VolunteerInline(admin.StackedInline):
    model = Volunteer
    can_delete = False
    verbose_name_plural = 'Volunteer Profile'

class JudgeInline(admin.StackedInline):
    model = Judge
    can_delete = False
    verbose_name_plural = 'Judge Profile'

class OrganiserInline(admin.StackedInline):
    model = Organiser
    can_delete = False
    verbose_name_plural = 'Organiser Profile'

# Extend User admin
class CustomUserAdmin(UserAdmin):
    inlines = (ParticipantInline, VolunteerInline, JudgeInline, OrganiserInline)

# Re-register User admin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
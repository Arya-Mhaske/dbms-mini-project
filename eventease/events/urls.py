from django.urls import path
from . import views

urlpatterns = [
    # Home pages
    path('organiser_home/', views.organiser_home_page, name='organiser_home_page'),
    path('organiser_logout/', views.organiser_logout, name='organiser_logout'),
    path('authority_home/', views.authority_home_page, name='authority_home_page'),
    path('authority_logout/', views.authority_logout, name='authority_logout'),
    path('volunteer_home/', views.volunteer_home_page, name='volunteer_home_page'),
    
    # Event Management
    path('create_event/', views.create_event, name='create_event'),
    path('create_venue/', views.create_venue, name='create_venue'),
    path('create_review_request/', views.create_review_request, name='create_review_request'),
    path('send_request_to_authority/', views.send_request_to_authority, name='send_request_to_authority'),
    path('request_event_confirmation/', views.request_event_confirmation, name='request_event_confirmation'),
    
    # Volunteer Management
    path('assign_judge_to_volunteer/', views.assign_judge_to_volunteer, name='assign_judge_to_volunteer'),
    path('assign_volunteer_tasks/', views.assign_volunteer_tasks, name='assign_volunteer_tasks'),
    path('manage_volunteers/', views.manage_volunteers, name='manage_volunteers'),
    
    # Budget Management
    path('allocate_event_budget/', views.allocate_event_budget, name='allocate_event_budget'),
    path('allocate_event_budget_page/', views.allocate_event_budget_page, name='allocate_event_budget_page'),
    path('allocate_event_budget_dedicated/', views.allocate_event_budget_dedicated, name='allocate_event_budget_dedicated'),
    
    # Sponsor Management
    path('create_sponsor_tier/', views.create_sponsor_tier, name='create_sponsor_tier'),
    path('create_sponsor_tier_dedicated/', views.create_sponsor_tier_dedicated, name='create_sponsor_tier_dedicated'),
    
    # Equipment Management
    path('assign_equipment_to_event/', views.assign_equipment_to_event, name='assign_equipment_to_event'),
    path('assign_equipment_dedicated/', views.assign_equipment_dedicated, name='assign_equipment_dedicated'),
    
    # Judge Assignment
    path('assign_judge_to_team/', views.assign_judge_to_team, name='assign_judge_to_team'),
    path('assign_judge_to_participant/', views.assign_judge_to_participant, name='assign_judge_to_participant'),
    path('assign_judge_dedicated/', views.assign_judge_dedicated, name='assign_judge_dedicated'),
    
    # Performance Management
    path('create_performance/', views.create_performance, name='create_performance'),
    path('manage_performances_dedicated/', views.manage_performances_dedicated, name='manage_performances_dedicated'),
    
    # View Data
    path('view_events/', views.view_events, name='view_events'),
    path('view_participants/', views.view_participants, name='view_participants'),
    path('view_volunteers/', views.view_volunteers, name='view_volunteers'),
    path('view_judges/', views.view_judges, name='view_judges'),
    path('view_teams/', views.view_teams, name='view_teams'),
    path('view_sponsors/', views.view_sponsors, name='view_sponsors'),
    path('view_equipment/', views.view_equipment, name='view_equipment'),
    path('view_venues/', views.view_venues, name='view_venues'),
    
    # Request Management
    path('view_request_details/<str:request_id>/', views.view_request_details, name='view_request_details'),
    path('delete_request/', views.delete_request, name='delete_request'),
    
    # Authority Actions
    path('approve_request/', views.approve_request, name='approve_request'),
    path('reject_request/', views.reject_request, name='reject_request'),
]

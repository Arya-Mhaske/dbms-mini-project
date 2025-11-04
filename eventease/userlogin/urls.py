from django.urls import path
from . import views

urlpatterns = [
    path('', views.signup_landing_page, name='signup_landing'),
    path('login/', views.login_view, name='login_view'),
    path('logout/', views.logout_view, name='logout_view'),

    # Participant registration
    path('participant/', views.signup_participant_page_view, name='signup_participant_page'),
    path('registration_type/', views.registration_type_selection_view, name='registration_type_selection'),
    path('team_selection/', views.team_selection_view, name='team_selection'),
    path('signup_for_participant/', views.signup_view_for_participant, name='signup_participant'),
    path('create_team/', views.create_team_view, name='create_team'),
    path('join_team/', views.join_team_view, name='join_team'),
    path('join_team_registration/', views.join_team_registration_view, name='join_team_registration'),
    
    # Other user registrations
    path('signup_for_volunteer/', views.signup_view_for_volunteer, name='signup_view_for_volunteer'),
    path('signup_for_judge/', views.signup_view_for_judge, name='signup_view_for_judge'),

    # Login views
    path('volunteer_login/', views.volunteer_login_view, name='volunteer_login'),
    path('organiser_login/', views.organiser_login_view, name='organiser_login'),
    path('authority_login/', views.authority_login_view, name='authority_login'),
]

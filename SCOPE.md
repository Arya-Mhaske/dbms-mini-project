# EventEase - Project Scope: Usability and Features

## Document Purpose
This document defines the scope of usability requirements and feature specifications for the EventEase Event Management System. It outlines what the system can do, who can use it, and how it should be used.

---

## 1. System Overview

### 1.1 Purpose
EventEase is a web-based event management platform that enables comprehensive coordination of events through role-based user interfaces, automated workflows, and integrated resource management.

### 1.2 Target Users
The system serves five distinct user roles:
- **Organisers**: Event planning and management staff
- **Authorities**: Review and approval personnel
- **Participants**: Individuals or teams competing in events
- **Volunteers**: Support staff assisting with event execution
- **Judges**: Evaluation personnel for event competitions

---

## 2. Feature Scope

### 2.0 SYSTEM FEATURES

EventEase provides comprehensive event management capabilities across five user roles (Organisers, Authorities, Participants, Volunteers, Judges). Core features include: **Multi-role registration** with automatic registration number generation and dual database storage (MongoDB/SQLite); **Event management** with venue assignment, status tracking, and lifecycle management; **Participant and team management** supporting individual and team-based registrations with leader designation; **Volunteer management** with assignment to judges and teams; **Judge management** with event-specific assignment to teams and participants; **Budget and sponsor management** featuring tier creation, sponsor registration with payment tracking, and budget allocation to events; **Equipment management** with catalog creation, fragility tracking, and event assignment; **Performance management** with scheduling, genre classification, and status tracking; **Request and approval workflow** enabling organisers to submit planning requests with automatic validation of required components (budgets, equipment, volunteers, judges, performances) for authority review and approval; and **Comprehensive data viewing** with search, filtering, and role-based access to events, participants, teams, volunteers, judges, sponsors, equipment, and venues. The system enforces role-based access control, provides dedicated dashboards for each user type, and maintains data integrity across dual database systems.

### 2.1 User Registration and Authentication

#### 2.1.1 Registration Features
- **Multi-role registration support**:
  - Participant registration (individual or team-based)
  - Volunteer registration with role specification
  - Judge registration with event association
  - Organiser registration (administrative access)
- **Registration number generation**: Automatic unique registration number assignment (P####, V####, J####, T####)
- **Account creation**: User accounts linked to Django authentication system
- **Data synchronization**: Dual storage in MongoDB and SQLite3

#### 2.1.2 Authentication Features
- **Role-based login**: Separate login interfaces for volunteers, organisers, and authorities
- **Session management**: Secure session-based authentication
- **Access control**: Role-based access to features and dashboards
- **Password security**: Django's built-in password hashing and validation

#### 2.1.3 Registration Workflows
- **Participant Registration**:
  - Individual registration for solo participants
  - Team creation (team leader registration)
  - Join existing team functionality
  - Event selection during registration
- **Team Management**:
  - Create new teams with team leader designation
  - Join existing teams
  - Team size management (max members tracking)

---

### 2.2 Event Management

#### 2.2.1 Event Creation and Management
- **Event creation**: Create events with:
  - Event name and description
  - Start and end dates/times
  - Status tracking (upcoming, ongoing, completed, cancelled)
  - Venue assignment
- **Event viewing**: View all events with filtering and search capabilities
- **Event status management**: Track event lifecycle stages
- **Event editing**: Modify event details (organiser-only)

#### 2.2.2 Venue Management
- **Venue creation**: Add venues with:
  - Address and location details
  - Capacity information
  - Availability status
- **Venue assignment**: Link venues to events
- **Venue viewing**: View all venues and their availability
- **Capacity tracking**: Monitor venue capacity usage

---

### 2.3 Participant and Team Management

#### 2.3.1 Participant Management
- **Participant registration**:
  - Personal information (name, college, department, year, date of birth)
  - Event association
  - Team assignment (optional)
- **Participant viewing**: View all participants with filtering options
- **Participant search**: Search by name, registration number, or event
- **Team assignment tracking**: View participant-team relationships

#### 2.3.2 Team Management
- **Team creation**: Create teams with:
  - Team name
  - Team leader designation
  - Event association
- **Team membership**: 
  - Add members to teams
  - Track team composition
  - Manage team size limits
- **Team viewing**: View all teams with member details
- **Team-judge assignment**: Link judges to teams for evaluation

---

### 2.4 Volunteer Management

#### 2.4.1 Volunteer Registration
- **Volunteer signup**: Register with:
  - Personal information
  - Academic details (department, year, roll number)
  - College affiliation
- **Role specification**: Volunteers can specify their preferred roles

#### 2.4.2 Volunteer Assignment
- **Assignment to judges**: Assign volunteers to assist specific judges
- **Assignment to teams**: Assign volunteers to support specific teams
- **Assignment management**: View and modify volunteer assignments
- **Volunteer dashboard**: Personalized dashboard showing assignments and tasks
- **Volunteer viewing**: Organisers can view all volunteers and their assignments

---

### 2.5 Judge Management

#### 2.5.1 Judge Registration
- **Judge signup**: Register with:
  - Personal information
  - Event association (judges are event-specific)
- **Event assignment**: Judges are linked to specific events at registration

#### 2.5.2 Judge Assignment
- **Team assignment**: Assign judges to evaluate teams
- **Individual participant assignment**: Assign judges to evaluate individual participants
- **Assignment viewing**: View all judge assignments
- **Assignment management**: Add or remove judge assignments

---

### 2.6 Budget and Sponsor Management

#### 2.6.1 Sponsor Tier Management
- **Tier creation**: Create sponsor tiers with:
  - Tier ID and name
  - Benefits list
  - Provisions list
- **Tier management**: View and edit sponsor tiers
- **Multi-tier system**: Support for multiple sponsorship levels (Gold, Silver, Bronze, etc.)

#### 2.6.2 Sponsor Management
- **Sponsor registration**: Add sponsors with:
  - Company name and title
  - Event association
  - Sponsorship type (monetary, equipment, food, venue, other)
  - Payment status tracking
  - Tier assignment
- **Sponsor viewing**: View all sponsors with filtering
- **Payment tracking**: Monitor payment status (pending, paid, cancelled)

#### 2.6.3 Budget Allocation
- **Budget allocation**: Allocate budgets from sponsors to events:
  - Allotted amount specification
  - Organiser assignment
  - Sponsor association
  - Event linking
- **Budget tracking**: 
  - View total allocated amounts
  - Track allocation counts
  - Monitor budget distribution
- **Budget summaries**: Comprehensive budget reports by event and sponsor

---

### 2.7 Equipment Management

#### 2.7.1 Equipment Catalog
- **Equipment registration**: Add equipment with:
  - Equipment name
  - Location details
  - Fragility level (low, medium, high, fragile)
  - Logistic notes
- **Equipment viewing**: View all equipment items with details
- **Inventory management**: Track equipment availability

#### 2.7.2 Equipment Assignment
- **Event assignment**: Assign equipment to events:
  - Select equipment items
  - Specify quantities
  - Add allocation notes
- **Assignment tracking**: View equipment assigned to each event
- **Assignment management**: Modify or remove equipment assignments

---

### 2.8 Performance Management

#### 2.8.1 Performance Creation
- **Performance scheduling**: Create performances with:
  - Start and end times
  - Performance description
  - Genre classification
  - Status tracking (scheduled, ongoing, completed, cancelled)
  - Participant association
  - Equipment requirement linking
  - Event association
- **Performance management**: 
  - Create multiple performances per event
  - Link performances to participants and equipment
  - Update performance status

#### 2.8.2 Performance Viewing
- **Performance dashboard**: View all performances with filtering
- **Performance details**: Detailed view of performance information
- **Performance status**: Track performance lifecycle

---

### 2.9 Request and Approval Workflow

#### 2.9.1 Event Planning Dashboard
- **Comprehensive planning interface**: Single dashboard showing all event planning components:
  - Volunteer assignments
  - Budget allocations
  - Equipment assignments
  - Judge assignments
  - Performance schedules
- **Validation system**: Automatic validation of required components before submission
- **Planning completeness check**: Verify all required elements are in place

#### 2.9.2 Review Request Creation
- **Review request submission**: Create review requests for event confirmation:
  - Select event
  - Add review notes (optional)
  - Validate all required components
  - Submit to authority
- **Request tracking**: Track request status and history

#### 2.9.3 Authority Review and Approval
- **Request viewing**: Authorities can view all pending requests
- **Detailed request review**: View complete event planning details:
  - Event information
  - Budget allocations
  - Equipment assignments
  - Volunteer assignments
  - Judge assignments
  - Performance schedules
- **Approval actions**:
  - Approve requests
  - Reject requests with reason
  - View request history
- **Status updates**: Real-time status tracking (pending, approved, rejected)

---

### 2.10 Data Viewing and Reporting

#### 2.10.1 View Capabilities
All user roles have access to view relevant data:
- **Events**: Comprehensive event listings
- **Participants**: Participant directories
- **Volunteers**: Volunteer listings with assignments
- **Judges**: Judge directories with assignments
- **Teams**: Team rosters and members
- **Sponsors**: Sponsor information with tier details
- **Equipment**: Equipment inventory
- **Venues**: Venue directory with availability

#### 2.10.2 Filtering and Search
- **Event-based filtering**: Filter data by event
- **Search functionality**: Search by name, registration number, or ID
- **Status filtering**: Filter by status (where applicable)

---

## 3. Usability Scope

### 3.1 User Interface Requirements

#### 3.1.1 Design Standards
- **Modern, responsive design**: Gradient backgrounds, card-based layouts
- **Consistent styling**: Uniform design language across all pages
- **Professional appearance**: Clean, organized interface suitable for institutional use
- **Visual hierarchy**: Clear distinction between sections and information types

#### 3.1.2 Navigation
- **Intuitive navigation**: Clear navigation paths between features
- **Role-based menus**: Customized navigation based on user role
- **Breadcrumb trails**: Easy navigation back to previous pages
- **Quick actions**: Prominent action buttons for common tasks

#### 3.1.3 Forms and Input
- **User-friendly forms**: Clear labels and input fields
- **Form validation**: Real-time and server-side validation
- **Error messaging**: Clear, actionable error messages
- **Success feedback**: Confirmation messages for completed actions
- **Input helpers**: Date pickers, dropdowns, and other input aids

### 3.2 Role-Based Dashboards

#### 3.2.1 Organiser Dashboard
- **Overview statistics**: Quick view of events, participants, volunteers, etc.
- **Quick actions**: Direct links to common tasks
- **Recent activity**: Display of recent operations
- **Status indicators**: Visual indicators for event status, completion status
- **Planning dashboard**: Comprehensive view of event planning components

#### 3.2.2 Authority Dashboard
- **Pending requests**: List of requests awaiting review
- **Request history**: Past approvals and rejections
- **Event overview**: Summary of all events and their status
- **Quick review**: Easy access to request details

#### 3.2.3 Volunteer Dashboard
- **Personal information**: Volunteer details
- **Assignments**: Display of judge or team assignments
- **Task list**: List of assigned tasks
- **Event information**: Events they are assigned to

#### 3.2.4 Participant Dashboard
- **Registration details**: Personal and event information
- **Team information**: Team details (if part of a team)
- **Performance schedule**: Upcoming performances
- **Event information**: Registered events

#### 3.2.5 Judge Dashboard
- **Personal information**: Judge details
- **Assignments**: Teams and participants assigned for evaluation
- **Event information**: Events they are judging
- **Evaluation tools**: Access to evaluation-related features

### 3.3 User Experience Requirements

#### 3.3.1 Accessibility
- **Clear labeling**: All form fields and buttons clearly labeled
- **Error prevention**: Validation prevents common input errors
- **Feedback mechanisms**: Success/error messages for all actions
- **Loading states**: Indication when operations are in progress

#### 3.3.2 Efficiency
- **Quick registration**: Streamlined registration process
- **Bulk operations**: Where applicable, support for bulk actions
- **Search and filter**: Quick data retrieval through search and filtering
- **Shortcuts**: Quick navigation to frequently used features

#### 3.3.3 Clarity
- **Clear instructions**: Helpful text and instructions on forms
- **Consistent terminology**: Uniform use of terms throughout the system
- **Status visibility**: Clear indication of system and request status
- **Data organization**: Logical grouping and organization of information

---

## 4. Technical Usability

### 4.1 Performance
- **Fast page loads**: Optimized queries and data retrieval
- **Responsive interactions**: Quick response to user actions
- **Efficient database operations**: Optimized MongoDB and SQLite queries

### 4.2 Reliability
- **Data integrity**: Consistent data across MongoDB and SQLite
- **Error handling**: Graceful handling of errors
- **Connection management**: Robust MongoDB connection handling
- **Data validation**: Comprehensive validation at multiple levels

### 4.3 Security Usability
- **Secure authentication**: Protected login process
- **Session management**: Secure session handling
- **CSRF protection**: Protection against cross-site request forgery
- **Input sanitization**: Protection against malicious input

---

## 5. Workflow Usability

### 5.1 Registration Workflow
1. User selects role
2. User fills registration form
3. System validates input
4. System generates registration number
5. User account created
6. User receives confirmation

### 5.2 Event Planning Workflow
1. Organiser creates event and venue
2. Organiser creates review request
3. Organiser plans event:
   - Allocates budgets
   - Assigns equipment
   - Assigns volunteers
   - Assigns judges
   - Creates performances
4. System validates completeness
5. Organiser submits confirmation request
6. Authority reviews request
7. Authority approves/rejects
8. System updates status accordingly

### 5.3 Team Formation Workflow
1. Participant selects event
2. Participant chooses registration type (individual/team)
3. If team: Create team or join existing
4. Fill registration form
5. System creates team (if new) and participant
6. Participant receives confirmation

---

## 6. Feature Limitations and Boundaries

### 6.1 Out of Scope (Current Version)
- **Real-time notifications**: Email/SMS notifications not implemented
- **Payment processing**: No payment gateway integration
- **Mobile app**: No native mobile application
- **Advanced analytics**: Limited reporting beyond basic views
- **Calendar integration**: No external calendar sync
- **Document management**: No file upload/download for documents
- **Social features**: No social media integration or sharing
- **Multi-language support**: English only
- **Advanced search**: Basic search only, no advanced query builder
- **Audit logging**: No comprehensive audit trail
- **Backup/restore**: No automated backup/restore interface
- **API access**: No REST API for external integrations

### 6.2 Scalability Considerations
- **Current capacity**: Designed for institutional/medium-scale events
- **Database limits**: MongoDB and SQLite3 capacity constraints
- **Concurrent users**: No specified maximum concurrent user limit
- **Event size**: No hard limit on participants per event (limited by venue capacity)

---

## 7. Usability Testing Scope

### 7.1 Functional Testing Areas
- Registration process for all user types
- Login and authentication
- Event creation and management
- Resource assignment (volunteers, judges, equipment)
- Budget allocation
- Request submission and approval workflow
- Data viewing and search

### 7.2 User Experience Testing Areas
- Navigation intuitiveness
- Form usability
- Error message clarity
- Dashboard information clarity
- Mobile responsiveness (basic)
- Cross-browser compatibility

---

## 8. Documentation Scope

### 8.1 User Documentation
- **User guides**: Role-specific guides for each user type
- **Feature documentation**: How-to guides for major features
- **FAQ**: Common questions and answers

### 8.2 Technical Documentation
- **System architecture**: Technical architecture documentation
- **Database schema**: MongoDB and SQLite schema documentation
- **API documentation**: Internal function documentation (if applicable)

---

## 9. Support and Maintenance Scope

### 9.1 User Support
- **Error reporting**: Mechanism for users to report issues
- **Help documentation**: Accessible help within the system
- **Contact information**: Support contact details (if applicable)

### 9.2 System Maintenance
- **Database maintenance**: Regular database health checks
- **Connection monitoring**: MongoDB connection status monitoring
- **Data synchronization**: Ensuring MongoDB and SQLite consistency

---

## 10. Success Criteria

### 10.1 Functional Success
- All features work as specified
- Data integrity maintained across databases
- Workflows complete without errors
- Role-based access properly enforced

### 10.2 Usability Success
- Users can complete primary tasks without training
- Navigation is intuitive
- Forms are easy to use
- Error messages are helpful
- Dashboard information is clear and actionable

---

## Appendix A: Feature Matrix by User Role

| Feature | Organiser | Authority | Participant | Volunteer | Judge |
|---------|-----------|-----------|------------|-----------|-------|
| Create Events | ✅ | ❌ | ❌ | ❌ | ❌ |
| Create Venues | ✅ | ❌ | ❌ | ❌ | ❌ |
| View Events | ✅ | ✅ | ✅ | ✅ | ✅ |
| Register Participants | ❌ | ❌ | ✅ | ❌ | ❌ |
| Create Teams | ❌ | ❌ | ✅ | ❌ | ❌ |
| View Participants | ✅ | ✅ | ✅ | ✅ | ✅ |
| Register Volunteers | ❌ | ❌ | ❌ | ✅ | ❌ |
| Manage Volunteers | ✅ | ❌ | ❌ | ❌ | ❌ |
| Register Judges | ❌ | ❌ | ❌ | ❌ | ✅ |
| Assign Judges | ✅ | ❌ | ❌ | ❌ | ❌ |
| Manage Budgets | ✅ | ✅ | ❌ | ❌ | ❌ |
| Manage Sponsors | ✅ | ✅ | ❌ | ❌ | ❌ |
| Manage Equipment | ✅ | ✅ | ❌ | ❌ | ❌ |
| Create Performances | ✅ | ❌ | ❌ | ❌ | ❌ |
| Submit Requests | ✅ | ❌ | ❌ | ❌ | ❌ |
| Approve/Reject Requests | ❌ | ✅ | ❌ | ❌ | ❌ |
| View All Data | ✅ | ✅ | Limited | Limited | Limited |

---

## Document Version
- **Version**: 1.0
- **Last Updated**: 2024
- **Author**: EventEase Development Team

---

## Revision History
| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 1.0 | 2024 | Initial scope document | Development Team |


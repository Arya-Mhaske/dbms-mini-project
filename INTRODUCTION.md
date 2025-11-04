# Introduction to EventEase

## Overview

EventEase is a comprehensive web-based Event Management System designed to streamline and automate the complex process of organizing, and managing events. Built with modern web technologies, EventEase provides a centralized platform for event organizers, participants, volunteers, judges, and authorities to efficiently coordinate all aspects of event planning and management.

The system addresses the challenges faced in event management by providing an integrated solution that handles:
- Participant registration and team formation
- Volunteer coordination and assignment
- Judge allocation and performance evaluation
- Budget management and sponsor tracking
- Equipment allocation and logistics
- Performance scheduling and management
- Authority approval workflows

EventEase is built using a hybrid database architecture that combines the strengths of both relational and NoSQL databases:

- Backend Framework: Django 5.2.6 (Python)
- Primary Database: MongoDB (NoSQL) - For flexible schema design and document storage
- Frontend: HTML5, CSS3 with inline styling
- Authentication: Django's built-in authentication system
- Session Management: Django sessions for user state management

The application follows a modular architecture with two main Django applications:

1. userlogin: Handles user authentication, registration, and role-based access control
2. events: Manages all event-related operations, data management, and workflows

## User Roles

EventEase supports multiple user roles, each with specific permissions and functionalities:

### 1. **Organiser**
- Create and manage events
- Create venues and manage availability
- Allocate budgets and manage sponsor tiers
- Assign volunteers to judges and teams
- Assign equipment to events
- Assign judges to teams and participants
- Manage performances
- Submit event confirmation requests to authorities
- View comprehensive reports and summaries

### 2. **Authority**
- Review event planning requests
- Approve or reject event confirmations
- Monitor event status and compliance
- Access detailed event planning information

### 3. **Participant**
- Register individually or as part of a team
- Join existing teams
- View event details and their assigned teams
- Track performance schedules

### 4. **Volunteer**
- Register and specify their roles
- View their assignments (to judges or teams)
- Access volunteer-specific dashboard

### 5. **Judge**
- Register for specific events
- View assigned teams and participants
- Access judge-specific dashboard

## System Features

EventEase provides a comprehensive suite of features organized into functional modules. The following sections detail all system features available to different user roles.

---

### 1. User Registration & Authentication Features

#### 1.1 Multi-Role Registration System
- **Participant Registration**
  - Individual participant registration with personal details (name, college, department, year, date of birth)
  - Registration number auto-generation (P#### format)
  - Event selection during registration
  - Option to register as team lead or team member
  - Team creation during registration
  - Join existing team functionality
  - Individual participant registration without team assignment
  
- **Volunteer Registration**
  - Volunteer registration with role specification
  - Role types: Registration Desk, Technical Support, Event Coordination, etc.
  - Department and academic year tracking
  - Registration number auto-generation (V#### format)
  - College and roll number tracking
  
- **Judge Registration**
  - Judge registration for specific events
  - Event association during registration
  - Registration number auto-generation (J#### format)
  - Personal information capture
  
- **Organiser Registration**
  - Administrative account creation
  - Designation and department tracking
  - College affiliation management

#### 1.2 Authentication System
- **Role-Based Login Interfaces**
  - Separate login pages for volunteers, organisers, and authorities
  - Unified login page for general users
  - Role-specific authentication flows
  
- **Session Management**
  - Secure session-based authentication
  - Session state preservation
  - Automatic session timeout handling
  
- **Access Control**
  - Role-based feature access
  - Dashboard redirection based on user role
  - Protected routes with authentication checks

#### 1.3 Team Management Features
- **Team Creation**
  - Create new teams with unique team IDs (T#### format)
  - Designate team lead during creation
  - Event association for teams
  - Team name customization
  
- **Team Joining**
  - Browse available teams for events
  - Join existing teams as member
  - Team capacity management
  - Team selection interface

---

### 2. Event Management Features

#### 2.1 Event Creation & Configuration
- **Event Creation**
  - Create events with comprehensive details:
    - Event name and description
    - Start date and time
    - End date and time
    - Venue selection from available venues
    - Event status management (Planning, Active, Completed, Cancelled)
  - Unique event ID generation
  - Event description and metadata storage

#### 2.2 Venue Management
- **Venue Creation**
  - Create venues with address and location details
  - Capacity specification (number of attendees)
  - Availability status tracking (Available/Not Available)
  - Venue ID management
  
- **Venue Viewing**
  - View all venues in the system
  - Filter venues by availability
  - Capacity information display
  - Venue selection during event creation

#### 2.3 Event Status Tracking
- **Status Lifecycle**
  - Planning: Initial event creation
  - Pending Confirmation: Awaiting authority approval
  - Approved: Authorized by authority
  - Rejected: Denied by authority
  - Active: Event in progress
  - Completed: Event finished
  - Cancelled: Event cancelled

#### 2.4 Event Viewing & Search
- **View All Events**
  - Display comprehensive event list
  - Event details including dates, venue, status
  - Event ID and name display
  - Status-based filtering capability

---

### 3. Participant & Team Management Features

#### 3.1 Participant Management
- **Registration Options**
  - Individual registration (without team)
  - Team-based registration
  - Registration type selection interface
  
- **Participant Viewing**
  - View all registered participants
  - Filter by event, team, or college
  - Participant details display:
    - Registration number
    - Name, college, department
    - Year of study
    - Associated team and event

#### 3.2 Team Management
- **Team Operations**
  - Create new teams for events
  - Join existing teams
  - Team lead designation
  - Team member management
  
- **Team Viewing**
  - View all teams across events
  - Team details including:
    - Team ID and name
    - Associated event
    - Team lead information
    - Team member count

---

### 4. Volunteer Management Features

#### 4.1 Volunteer Registration
- **Registration Details**
  - Personal information capture
  - Role specification (volunteer responsibilities)
  - Department and academic year
  - College affiliation
  - Roll number tracking

#### 4.2 Volunteer Assignment System
- **Assign to Judges**
  - Assign volunteers to specific judges
  - Judge-volunteer relationship management
  - Support role designation
  
- **Assign to Teams**
  - Assign volunteers to teams
  - Team-specific volunteer support
  - Multiple team assignment capability
  
- **Assignment Management**
  - View volunteer-judge assignments
  - View volunteer-team assignments
  - Delete/modify assignments
  - Assignment status tracking

#### 4.3 Volunteer Viewing & Management
- **View All Volunteers**
  - Comprehensive volunteer list
  - Filter by role, department, or assignment
  - Volunteer details display
  - Assignment status indicators

#### 4.4 Volunteer Dashboard
- **Volunteer Home Page**
  - Personalized dashboard for volunteers
  - View assigned judge (if applicable)
  - View assigned team (if applicable)
  - Role and assignment information display
  - Quick access to relevant information

---

### 5. Judge Management Features

#### 5.1 Judge Registration
- **Registration Process**
  - Judge registration for specific events
  - Personal information capture
  - Event association
  - Registration number generation (J#### format)

#### 5.2 Judge Assignment System
- **Assign to Teams**
  - Assign judges to specific teams
  - Team-judge relationship management
  - Multiple team assignment capability
  
- **Assign to Participants**
  - Assign judges to individual participants
  - Participant-judge relationship management
  - Individual competition evaluation support
  
- **Assignment Management**
  - View all judge-team assignments
  - View all judge-participant assignments
  - Delete/modify assignments
  - Assignment validation

#### 5.3 Judge Viewing
- **View All Judges**
  - Comprehensive judge list
  - Filter by event
  - Judge details display
  - Assignment information

#### 5.4 Dedicated Judge Assignment Interface
- **Unified Assignment Page**
  - Combined interface for team and participant assignments
  - Dropdown selection for judges, teams, and participants
  - Real-time assignment creation
  - Assignment summary display

---

### 6. Budget & Sponsor Management Features

#### 6.1 Sponsor Tier Management
- **Create Sponsor Tiers**
  - Define sponsor tier levels (e.g., Gold, Silver, Bronze, Platinum)
  - Set tier-specific benefits (array of benefits)
  - Set tier-specific provisions (array of provisions)
  - Tier ID and name management
  
- **Tier Benefits Management**
  - Define multiple benefits per tier
  - Examples: Logo placement, stage mentions, booth space
  - Flexible benefit structure
  
- **Tier Provisions Management**
  - Define provisions per tier
  - Examples: Complimentary passes, refreshments, promotional materials
  - Customizable provision lists

#### 6.2 Budget Allocation
- **Allocate Event Budgets**
  - Allocate sponsor budgets to events
  - Select sponsor from available sponsors
  - Select tier for budget calculation
  - Set allotted amount
  - Link to organising organiser
  - Event association
  
- **Budget Calculation**
  - Tier-based budget suggestions
  - Custom amount entry
  - Budget tracking per event
  - Total budget aggregation

#### 6.3 Sponsor Management
- **Sponsor Registration**
  - Create sponsor records
  - Company name and sponsor title
  - Tier association
  - Payment status tracking
  - Sponsorship kind (Monetary, In-kind, etc.)
  - Event association

#### 6.4 Budget Viewing & Reporting
- **Budget Allocations Display**
  - View all budget allocations
  - Filter by event or sponsor
  - Budget summary statistics:
    - Total allocated amount
    - Number of allocations
    - Per-sponsor breakdown
    - Per-event breakdown

#### 6.5 Dedicated Budget Management Interface
- **Budget Allocation Page**
  - Standalone budget allocation interface
  - Sponsor selection dropdown
  - Tier selection with auto-calculated amounts
  - Amount entry and validation
  - Budget allocation history

---

### 7. Equipment Management Features

#### 7.1 Equipment Catalog
- **Equipment Registration**
  - Create equipment records with details:
    - Equipment name
    - Location/storage information
    - Fragility rating (High, Medium, Low)
    - Logistic notes and special requirements
  
- **Equipment Viewing**
  - View all equipment in catalog
  - Filter by location or fragility
  - Equipment details display
  - Availability status

#### 7.2 Equipment Assignment
- **Assign to Events**
  - Assign equipment to specific events
  - Quantity specification per assignment
  - Allocation notes for special requirements
  - Equipment-event relationship management
  
- **Assignment Management**
  - View all equipment assignments
  - Filter by event
  - Delete/modify assignments
  - Quantity tracking

#### 7.3 Equipment Summary
- **Inventory Tracking**
  - Total equipment items count
  - Total quantity assigned
  - Per-event equipment summary
  - Equipment availability status

#### 7.4 Dedicated Equipment Management Interface
- **Equipment Assignment Page**
  - Standalone equipment assignment interface
  - Event selection
  - Equipment selection with availability display
  - Quantity entry
  - Allocation notes field

---

### 8. Performance Management Features

#### 8.1 Performance Creation
- **Create Performances**
  - Schedule performances with details:
    - Start time and end time
    - Performance description
    - Genre classification
    - Status (Scheduled, Completed, Cancelled)
    - Participant association
    - Equipment requirement linking
    - Event association

#### 8.2 Performance Scheduling
- **Schedule Management**
  - Time slot allocation
  - Duration tracking
  - Conflict detection (if implemented)
  - Performance timeline view

#### 8.3 Performance Viewing
- **Performance Display**
  - View all performances
  - Filter by event, participant, genre, or status
  - Performance details including:
    - Participant information
    - Time schedule
    - Equipment requirements
    - Status indicators

#### 8.4 Performance Management
- **Performance Operations**
  - Create new performances
  - Update performance details
  - Delete performances
  - Status updates

#### 8.5 Dedicated Performance Management Interface
- **Performance Management Page**
  - Unified interface for performance operations
  - Participant selection
  - Equipment selection
  - Time slot entry
  - Genre and status management
  - Performance list display

---

### 9. Request & Approval Workflow Features

#### 9.1 Review Request Creation
- **Create Review Requests**
  - Organisers create review requests for events
  - Event selection from available events
  - Request status tracking (REVIEW, APPROVED, REJECTED)
  - Request timestamp recording

#### 9.2 Event Planning Dashboard
- **Comprehensive Planning Interface**
  - Centralized dashboard for event planning
  - All planning components in one view:
    - Volunteer assignments summary
    - Budget allocations summary
    - Equipment assignments summary
    - Judge assignments summary
    - Performance schedule summary

#### 9.3 Validation System
- **Automatic Validation**
  - Validates all required components before submission:
    - At least one volunteer must be assigned
    - Budget must be allocated
    - Equipment must be assigned
    - Judges must be assigned to all teams
    - Judges must be assigned to all participants
    - At least one performance must be created
  - Real-time validation status display
  - Checklist interface showing completion status

#### 9.4 Planning Checklist
- **Component Tracking**
  - Visual checklist showing:
    - ✓ Volunteers Managed status
    - ✓ Budget Allocated status
    - ✓ Equipment Assigned status
    - ✓ Judges Assigned status
    - ✓ Performances Managed status
  - Color-coded status indicators (green for complete, red for required)
  - Overall readiness indicator

#### 9.5 Confirmation Request Submission
- **Submit for Approval**
  - Submit event confirmation request to authority
  - Optional confirmation notes field
  - Request validation before submission
  - Disabled submission if requirements not met

#### 9.6 Request Management
- **View Requests**
  - Organisers can view all their review requests
  - Request status display
  - Request date and time tracking
  - Link to detailed request view
  
- **Delete Requests**
  - Delete review requests (only if status is REVIEW)
  - Cannot delete approved/rejected requests

#### 9.7 Request Details Viewing
- **Detailed Request Information**
  - Comprehensive request details page
  - All event planning components displayed:
    - Event information
    - Managed volunteers list
    - Budget allocations with sponsor details
    - Equipment assignments
    - Judge assignments (teams and participants)
    - Performance schedule
  - Review notes and confirmation notes display

---

### 10. Authority Features

#### 10.1 Authority Dashboard
- **Authority Home Page**
  - Personalized dashboard for authorities
  - Pending review requests display
  - Request status overview
  - Quick access to request details

#### 10.2 Request Review
- **Review Event Requests**
  - View pending review requests
  - Access detailed request information
  - Review all planning components
  - Examine event details and configurations

#### 10.3 Approval Actions
- **Approve Requests**
  - Approve event confirmation requests
  - Update request status to APPROVED
  - Update event status accordingly
  - Store approval timestamp
  - Optional approval notes

#### 10.4 Rejection Actions
- **Reject Requests**
  - Reject event confirmation requests
  - Update request status to REJECTED
  - Store rejection reason/notes
  - Update event status accordingly
  - Rejection timestamp recording

#### 10.5 Request Status Monitoring
- **Status Tracking**
  - Monitor all request statuses
  - Filter by status (REVIEW, APPROVED, REJECTED)
  - Request history viewing
  - Event status correlation

---

### 11. Viewing & Reporting Features

#### 11.1 Comprehensive Data Viewing
- **View All Entities**
  - View All Events: Complete event listing with details
  - View All Participants: Participant directory with filters
  - View All Volunteers: Volunteer list with assignments
  - View All Judges: Judge directory with event associations
  - View All Teams: Team listing with event and member info
  - View All Sponsors: Sponsor directory with tier information
  - View All Equipment: Equipment catalog with location details
  - View All Venues: Venue listing with capacity information

#### 11.2 Summary Reports
- **Budget Summaries**
  - Total allocated budget per event
  - Number of budget allocations
  - Sponsor-wise breakdown
  - Tier-wise distribution

- **Equipment Summaries**
  - Total equipment items count
  - Total quantity assigned
  - Per-event equipment summary
  - Equipment utilization statistics

- **Assignment Summaries**
  - Judge assignment counts (teams and participants)
  - Volunteer assignment counts
  - Team-participant associations
  - Performance schedule summary

#### 11.3 Quick Actions
- **Navigation Links**
  - Quick access links to all viewing pages
  - Direct links to management interfaces
  - Dashboard shortcuts
  - Role-specific quick actions

---

### 12. Data Management Features

#### 12.1 CRUD Operations
- **Create Operations**
  - Create events, venues, teams, sponsors, equipment, etc.
  - Create assignments and relationships
  - Create performances and schedules
  
- **Read Operations**
  - View all entities and relationships
  - Detailed information display
  - Search and filter capabilities
  
- **Update Operations**
  - Modify entity details
  - Update assignments
  - Change statuses
  
- **Delete Operations**
  - Delete entities with proper validation
  - Delete assignments
  - Cleanup operations

#### 12.2 Data Synchronization
- **Dual Database Storage**
  - MongoDB for primary data storage
  - SQLite for authentication and Django ORM
  - Synchronization between databases
  - Data consistency maintenance

#### 12.3 Temporary Data Management
- **Cleanup Operations**
  - Automatic cleanup of temporary planning data
  - Cleanup after request approval
  - Cleanup of expired assignments
  - Data archiving capability

---

### 13. User Interface Features

#### 13.1 Role-Specific Dashboards
- **Organiser Dashboard**
  - Event creation interface
  - Venue creation interface
  - Review request creation
  - Quick links to all management pages
  - Planning request status overview
  - Personal information display

- **Authority Dashboard**
  - Pending requests list
  - Request review interface
  - Approval/rejection actions
  - Request history

- **Volunteer Dashboard**
  - Assignment information display
  - Judge assignment (if applicable)
  - Team assignment (if applicable)
  - Role and personal information

#### 13.2 Interactive Forms
- **User-Friendly Input**
  - Dropdown selections for related entities
  - Date/time pickers
  - Text input fields with validation
  - Checkbox and radio button options
  - File upload support (if applicable)

#### 13.3 Data Tables
- **Comprehensive Data Display**
  - Sortable columns
  - Filterable rows
  - Pagination support
  - Responsive table design
  - Action buttons in rows

#### 13.4 Status Indicators
- **Visual Feedback**
  - Color-coded status indicators
  - Completion checkmarks
  - Warning and error messages
  - Success notifications
  - Progress indicators

#### 13.5 Navigation
- **Intuitive Navigation**
  - Quick action links
  - Breadcrumb navigation
  - Back to dashboard links
  - Logout functionality
  - Role-based menu items

---

### 14. Security & Access Control Features

#### 14.1 Authentication Security
- **Secure Login**
  - Password hashing (Django built-in)
  - Session-based authentication
  - Secure session management
  - Automatic logout on session expiry

#### 14.2 Access Control
- **Role-Based Access**
  - Feature access based on user role
  - Protected routes with authentication checks
  - Dashboard redirection based on role
  - Unauthorized access prevention

#### 14.3 CSRF Protection
- **Form Security**
  - Django CSRF token protection
  - Secure form submissions
  - POST request validation

#### 14.4 Input Validation
- **Data Validation**
  - Server-side validation
  - Required field validation
  - Data type validation
  - Format validation (dates, emails, etc.)
  - SQL injection prevention
  - XSS attack prevention

---

### 15. System Administration Features

#### 15.1 Registration Number Management
- **Auto-Generation**
  - Automatic registration number generation
  - Sequential numbering per role type
  - MongoDB-based number tracking
  - Unique number guarantee

#### 15.2 Database Management
- **Connection Management**
  - MongoDB connection handling
  - Connection error handling
  - Database query optimization
  - Transaction management

#### 15.3 Error Handling
- **Error Management**
  - Graceful error handling
  - User-friendly error messages
  - Error logging
  - Exception handling

#### 15.4 Logging & Monitoring
- **System Monitoring**
  - Operation logging
  - Error tracking
  - Performance monitoring
  - User activity tracking (if implemented)

## Database Design

EventEase uses a hybrid database approach:

### MongoDB Collections
The system utilizes MongoDB for flexible document storage with the following key collections:
- `participants` - Participant information and registrations
- `volunteers` - Volunteer details and assignments
- `judges` - Judge information and event assignments
- `teams` - Team details and event associations
- `events` - Event master data
- `venues` - Venue information
- `sponsors` - Sponsor details and tiers
- `sponsor_tiers` - Sponsorship tier definitions
- `equipment` - Equipment catalog
- `event_budgets` - Budget allocations
- `event_equipment` - Equipment-to-event assignments
- `judge_teams` - Judge-to-team mappings
- `judge_participant` - Judge-to-participant mappings
- `performances` - Performance scheduling
- `plan_requests_by_organiser` - Event planning requests
- `lastregno` - Registration number sequences

### SQLite3 Tables (Django ORM)
SQLite is used for Django's authentication system and as a mirror for MongoDB collections, providing:
- User authentication and authorization
- Django admin interface support
- Data synchronization capabilities

## Database Normalization Analysis

All models in EventEase conform to First Normal Form (1NF), Second Normal Form (2NF), and Third Normal Form (3NF), ensuring data integrity, reducing redundancy, and maintaining efficient database design. Below is a detailed analysis of each model's normalization compliance:

### Normal Form Definitions

**First Normal Form (1NF):**
- Each column contains atomic (indivisible) values
- Each column has a unique name within the table
- All rows are unique (no duplicate rows)
- Order of rows and columns is insignificant

**Second Normal Form (2NF):**
- Must satisfy 1NF
- All non-key attributes must be fully functionally dependent on the primary key
- For composite keys, every non-key attribute must depend on the entire key, not just part of it

**Third Normal Form (3NF):**
- Must satisfy 2NF
- No transitive dependencies - non-key attributes must not depend on other non-key attributes
- Every non-key attribute must depend only on the primary key

---

### 1. Participant Model

**Primary Key:** `id`

**Attributes:** `regno`, `fname`, `lname`, `college_name`, `department`, `year`, `dateofbirth`, `ename`, `team_id`

**1NF Compliance:**
- ✅ All attributes contain atomic values (single, indivisible values)
- ✅ Each attribute has a unique name
- ✅ No multi-valued attributes
- ✅ Each row is uniquely identified by `id`

**2NF Compliance:**
- ✅ Single primary key (`id`), so no partial dependencies possible
- ✅ All non-key attributes (`regno`, `fname`, `lname`, etc.) are fully functionally dependent on the primary key `id`
- ✅ Foreign keys (`ename`, `team_id`) are atomic and properly reference other entities

**3NF Compliance:**
- ✅ No transitive dependencies - all attributes directly depend on `id`
- ✅ Example: `fname` and `lname` depend on `id`, not on `regno` (even though `regno` is unique)
- ✅ `college_name` and `department` are independent attributes of the participant, not derived from each other

---

### 2. Volunteer Model

**Primary Key:** `id`

**Attributes:** `fname`, `lname`, `regno`, `role`, `assigned_to_team`, `assigned_to_judge`, `department`, `academic_year`, `rollno`, `college_name`

**1NF Compliance:**
- ✅ All attributes are atomic
- ✅ No composite or multi-valued attributes
- ✅ Each volunteer has a unique identifier (`id`)

**2NF Compliance:**
- ✅ Single primary key eliminates partial dependency concerns
- ✅ All attributes depend entirely on `id`
- ✅ Foreign key references (`assigned_to_team`, `assigned_to_judge`) are atomic

**3NF Compliance:**
- ✅ No transitive dependencies exist
- ✅ Each attribute is independent and directly related to the volunteer's `id`
- ✅ `college_name` and `department` are separate attributes, not dependent on each other

---

### 3. Judge Model

**Primary Key:** `id`

**Attributes:** `fname`, `lname`, `regno`, `ename`

**1NF Compliance:**
- ✅ All attributes contain atomic values
- ✅ Simple, flat structure with no nested data

**2NF Compliance:**
- ✅ Single primary key ensures full functional dependency
- ✅ All attributes directly depend on `id`

**3NF Compliance:**
- ✅ Minimal attributes with no transitive relationships
- ✅ `ename` (event name) is a foreign key reference, properly normalized

---

### 4. Team Model

**Primary Key:** `team_id` (string identifier)

**Attributes:** `team_name`, `event_id`

**1NF Compliance:**
- ✅ All attributes are atomic
- ✅ `team_id` serves as the primary key

**2NF Compliance:**
- ✅ Single primary key (`team_id`)
- ✅ `team_name` and `event_id` fully depend on `team_id`
- ✅ No partial dependencies

**3NF Compliance:**
- ✅ No transitive dependencies
- ✅ `team_name` and `event_id` are independent and directly related to `team_id`

---

### 5. Sponsor Model

**Primary Key:** `id`

**Attributes:** `cname`, `sponsor_title`, `ename`, `college_name`, `sponsorship_kind`, `payment_status`, `tier_id`

**1NF Compliance:**
- ✅ All attributes contain atomic values
- ✅ Each sponsor has a unique identifier

**2NF Compliance:**
- ✅ Single primary key (`id`)
- ✅ All attributes are fully functionally dependent on `id`
- ✅ Foreign keys (`ename`, `tier_id`) are properly normalized

**3NF Compliance:**
- ✅ No transitive dependencies
- ✅ `sponsor_title` directly depends on `id`, not on `tier_id` (the relationship is maintained via foreign key)
- ✅ All attributes independently describe the sponsor entity

---

### 6. SponsorTier Model

**Primary Key:** `id`

**Attributes:** `tier_id`, `tier_name`, `benefits`, `provisions`

**1NF Compliance:**
- ⚠️ **Note on MongoDB arrays:** In MongoDB, `benefits` and `provisions` are stored as arrays (`List[str]`). While this appears to violate 1NF in relational terms, MongoDB's document model treats arrays as atomic values for the document. However, for strict 1NF compliance in relational database terms, these would need to be normalized into separate tables.
- ✅ For relational normalization perspective: Arrays can be considered atomic within MongoDB's document model
- ✅ In SQLite mirror: Stored as JSON fields, maintaining atomicity at the field level

**2NF Compliance:**
- ✅ Single primary key ensures no partial dependencies
- ✅ `tier_name`, `benefits`, and `provisions` depend entirely on `id`

**3NF Compliance:**
- ✅ No transitive dependencies
- ✅ `tier_name`, `benefits`, and `provisions` are independent attributes of the tier

**Note:** If strict relational normalization is required, `benefits` and `provisions` could be normalized into separate `SponsorTierBenefits` and `SponsorTierProvisions` tables with foreign keys to `SponsorTier`.

---

### 7. Event Model

**Primary Key:** `id`

**Attributes:** `ename`, `edescription`, `startdate`, `enddate`, `status`, `venue_id`

**1NF Compliance:**
- ✅ All attributes are atomic
- ✅ Dates are stored as datetime objects (atomic)
- ✅ Text fields contain single values

**2NF Compliance:**
- ✅ Single primary key eliminates partial dependencies
- ✅ All attributes fully depend on `id`
- ✅ Foreign key `venue_id` is atomic

**3NF Compliance:**
- ✅ No transitive dependencies
- ✅ All attributes directly describe the event entity
- ✅ `status` is independent of other attributes

---

### 8. Venue Model

**Primary Key:** `id`

**Attributes:** `capacity`, `address`, `availability`

**1NF Compliance:**
- ✅ All attributes contain atomic values
- ✅ Simple, normalized structure

**2NF Compliance:**
- ✅ Single primary key
- ✅ All attributes fully depend on `id`

**3NF Compliance:**
- ✅ No transitive dependencies
- ✅ Each attribute independently describes the venue

---

### 9. Performance Model

**Primary Key:** `id`

**Attributes:** `starttime`, `endtime`, `pdescription`, `genre`, `status`, `participant_id`, `equipment_id`, `ename`

**1NF Compliance:**
- ✅ All attributes are atomic
- ✅ Date/time values are atomic
- ✅ Foreign keys are atomic identifiers

**2NF Compliance:**
- ✅ Single primary key
- ✅ All attributes fully depend on `id`
- ✅ Foreign key references are properly normalized

**3NF Compliance:**
- ✅ No transitive dependencies
- ✅ `genre` and `status` are independent attributes
- ✅ All attributes directly relate to the performance entity

---

### 10. Equipment Model

**Primary Key:** `id`

**Attributes:** `name`, `logistic_notes`, `location`, `fragility`

**1NF Compliance:**
- ✅ All attributes contain atomic values
- ✅ Text fields contain single, indivisible values

**2NF Compliance:**
- ✅ Single primary key
- ✅ All attributes fully depend on `id`

**3NF Compliance:**
- ✅ No transitive dependencies
- ✅ Each attribute independently describes equipment properties
- ✅ `location` and `fragility` are independent of each other

---

### 11. EventBudget Model (EventAggregateBudget)

**Primary Key:** `id`

**Attributes:** `allotted_amount`, `organiser_id`, `ename`, `sponsor_id`

**1NF Compliance:**
- ✅ All attributes are atomic
- ✅ Amount is a single numeric value
- ✅ Foreign keys are atomic

**2NF Compliance:**
- ✅ Single primary key ensures full functional dependency
- ✅ `allotted_amount` depends on the combination of event, organiser, and sponsor (represented by `id`)

**3NF Compliance:**
- ✅ No transitive dependencies
- ✅ `allotted_amount` directly depends on the budget allocation relationship (represented by `id`)
- ✅ Foreign key references maintain proper relationships without transitive dependencies

---

### 12. Organiser Model

**Primary Key:** `id`

**Attributes:** `fname`, `lname`, `designation`, `college_name`, `department`

**1NF Compliance:**
- ✅ All attributes are atomic
- ✅ Simple, flat structure

**2NF Compliance:**
- ✅ Single primary key
- ✅ All attributes fully depend on `id`

**3NF Compliance:**
- ✅ No transitive dependencies
- ✅ All attributes independently describe the organiser
- ✅ `college_name` and `department` are independent attributes

---

### 13. JudgeTeam (Join Table - Many-to-Many Relationship)

**Composite Primary Key:** `(judge_id, team_id)`

**Attributes:** Only composite key attributes (pure join table)

**1NF Compliance:**
- ✅ Each attribute is atomic
- ✅ Composite key properly identifies unique relationships

**2NF Compliance:**
- ✅ Since this is a pure join table with only key attributes, there are no non-key attributes to create partial dependencies
- ✅ The relationship itself is the data (judge assigned to team)
- ✅ Both components of the composite key are required for full functional dependency

**3NF Compliance:**
- ✅ No non-key attributes, so no transitive dependencies possible
- ✅ This is a normalized representation of the many-to-many relationship

---

### 14. EventSponsor (Join Table - Many-to-Many Relationship)

**Composite Primary Key:** `(event_id, sponsor_id)`

**Attributes:** Only composite key attributes

**1NF Compliance:**
- ✅ Atomic foreign key references
- ✅ Proper composite key structure

**2NF Compliance:**
- ✅ Pure join table - no non-key attributes to create partial dependencies
- ✅ Full functional dependency on composite key

**3NF Compliance:**
- ✅ No non-key attributes eliminate transitive dependency concerns

---

### 15. EventEquipment (Join Table - Many-to-Many Relationship)

**Composite Primary Key:** `(event_id, equipment_id)`

**Attributes:** May include `equipment_qty`, `allocation_notes` (if present in implementation)

**1NF Compliance:**
- ✅ All attributes are atomic
- ✅ Quantity and notes are atomic values

**2NF Compliance:**
- ✅ If `equipment_qty` and `allocation_notes` exist, they depend on the full composite key `(event_id, equipment_id)`
- ✅ Example: The quantity for a specific equipment-item in a specific event depends on both identifiers
- ✅ No attribute depends solely on `event_id` or `equipment_id` alone

**3NF Compliance:**
- ✅ No transitive dependencies
- ✅ All attributes directly relate to the event-equipment relationship
- ✅ `equipment_qty` and `allocation_notes` (if present) depend only on the composite key, not on each other

---

### Summary of Normalization Compliance

| Model | Primary Key | 1NF | 2NF | 3NF | Notes |
|-------|-------------|-----|-----|-----|-------|
| Participant | `id` | ✅ | ✅ | ✅ | Fully normalized |
| Volunteer | `id` | ✅ | ✅ | ✅ | Fully normalized |
| Judge | `id` | ✅ | ✅ | ✅ | Fully normalized |
| Team | `team_id` | ✅ | ✅ | ✅ | Fully normalized |
| Sponsor | `id` | ✅ | ✅ | ✅ | Fully normalized |
| SponsorTier | `id` | ⚠️* | ✅ | ✅ | Arrays in MongoDB (normalized in relational view) |
| Event | `id` | ✅ | ✅ | ✅ | Fully normalized |
| Venue | `id` | ✅ | ✅ | ✅ | Fully normalized |
| Performance | `id` | ✅ | ✅ | ✅ | Fully normalized |
| Equipment | `id` | ✅ | ✅ | ✅ | Fully normalized |
| EventBudget | `id` | ✅ | ✅ | ✅ | Fully normalized |
| Organiser | `id` | ✅ | ✅ | ✅ | Fully normalized |
| JudgeTeam | `(judge_id, team_id)` | ✅ | ✅ | ✅ | Join table - normalized |
| EventSponsor | `(event_id, sponsor_id)` | ✅ | ✅ | ✅ | Join table - normalized |
| EventEquipment | `(event_id, equipment_id)` | ✅ | ✅ | ✅ | Join table - normalized |

*Note: SponsorTier uses arrays for benefits and provisions. In MongoDB, these are treated as atomic document values. For strict relational 1NF, these could be normalized into separate tables, but MongoDB's document model accommodates this structure while maintaining data integrity.

### Benefits of Normalization in EventEase

1. **Data Integrity:** Eliminates redundant data and ensures consistency
2. **Update Efficiency:** Changes to entity attributes require updates in only one place
3. **Storage Optimization:** Reduces data duplication across the database
4. **Query Performance:** Normalized structure enables efficient joins and queries
5. **Maintainability:** Clear relationships and dependencies make the schema easier to maintain and extend
6. **Referential Integrity:** Foreign key relationships ensure data consistency across entities

## User Interface

EventEase features a modern, responsive user interface with:
- **Consistent Design Language**: Clean, professional design with gradient backgrounds and card-based layouts
- **Role-Specific Dashboards**: Customized dashboards for each user role
- **Interactive Forms**: User-friendly forms for data entry and management
- **Data Tables**: Comprehensive tables for viewing and managing data
- **Status Indicators**: Visual indicators for event status, completion status, and validation checks
- **Navigation**: Intuitive navigation with quick action links

## Key Workflows

### Event Planning Workflow
1. Organiser creates an event and selects a venue
2. Organiser creates a review request for the event
3. Organiser plans the event by:
   - Allocating budgets from sponsors
   - Assigning equipment to the event
   - Assigning volunteers to judges and teams
   - Assigning judges to teams/participants
   - Creating performances
4. System validates all required components
5. Organiser submits confirmation request to authority
6. Authority reviews and approves/rejects the request
7. Temporary planning data is cleaned up after approval

### Registration Workflow
1. User selects their role (Participant, Volunteer, Judge, Organiser)
2. User fills registration form with required details
3. System generates unique registration number
4. User data is stored in both MongoDB and SQLite
5. User can log in and access role-specific dashboard

## Security Features

- **Session-Based Authentication**: Secure session management for user authentication
- **Role-Based Access Control**: Different dashboards and functionalities based on user roles
- **CSRF Protection**: Django's built-in CSRF protection for form submissions
- **Input Validation**: Server-side validation for all user inputs
- **Secure Database Connections**: Encrypted MongoDB connections

## Scalability & Extensibility

EventEase is designed with scalability in mind:
- **Modular Architecture**: Easy to add new features or modify existing ones
- **Flexible Schema**: MongoDB's flexible schema allows for easy expansion
- **Separation of Concerns**: Clear separation between authentication, data management, and business logic
- **Template System**: Reusable templates for consistent UI/UX

## Future Enhancements

The system architecture supports potential enhancements such as:
- Real-time notifications
- Email/SMS integration
- Advanced reporting and analytics
- Mobile application support
- Integration with payment gateways
- Automated email communications
- Calendar integration
- Document management

## Conclusion

EventEase provides a comprehensive, scalable solution for event management, addressing the complexity of coordinating multiple stakeholders, resources, and activities. By leveraging modern web technologies and a hybrid database architecture, the system offers flexibility, performance, and ease of use for all user types involved in event planning and execution.


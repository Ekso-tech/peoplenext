# Training Management System - Complete Documentation

## Overview

This comprehensive Training Management System has been developed for the PeopleNext HRMS application to manage the complete training lifecycle from need identification to effectiveness evaluation, following the SPIC Training Process Flow.

## System Architecture

The system consists of **8 Core Doctypes** and **4 MIS Reports** covering all 9 steps of the training process flow:

### Core Doctypes

1. **Training Need** - Step 1: Training Need Identification
2. **Training Plan** - Steps 2 & 3: Monthly Training Plan Preparation and Finalization
3. **Training Event** - Steps 4, 5 & 6: Resource Identification, Communication, and Execution
4. **Training Budget** - Step 4: Budget Management and Multi-level Approvals
5. **Training Attendance** - Step 6: Attendance Tracking
6. **Training Feedback** - Step 7: Feedback Collection with Reminders and Escalation
7. **Training Effectiveness** - Step 8: 3-Month Post-Training Evaluation
8. Supporting Child Tables:
   - Training Plan Item
   - Training Event Employee
   - Training Budget Item

### MIS Reports

1. **Training Plan vs Actual** - Compare planned vs actual training execution
2. **Training Man Hours Report** - Track training hours by employee, department, or training
3. **Training Need vs Fulfilment** - Monitor need identification to fulfilment journey
4. **Training Budget Utilization** - Track budget allocation and utilization

---

## Detailed Module Description

### 1. Training Need (Step 1: Training Need Identification)

**Purpose**: Capture training needs from Leadership, HODs, and Employees

**Key Features**:
- Multiple identification sources (Employee Self, HOD, Leadership, Performance Appraisal, Skill Gap Analysis, Compliance)
- Priority levels (Low, Medium, High, Urgent)
- Two-level approval workflow (HOD → HR)
- Training category classification
- Estimated cost and participant count
- Status tracking from Draft to Completed

**Fields**:
- Employee details (Employee, Name, Department, Designation)
- Identification details (Identified By, Source, Date, Priority)
- Training details (Topic, Description, Skills to Develop, Justification)
- Training specifications (Category, Type, Duration, Timeframe)
- Approval tracking (HOD and HR approvals with dates)
- Budget information (Estimated Cost, Participants, Suggested Trainer)

**Automated Features**:
- Auto-populate employee details
- Status updates based on approvals
- Approval date tracking
- Consolidated needs list generation

---

### 2. Training Plan (Steps 2 & 3: Plan Preparation and Finalization)

**Purpose**: Create monthly training plans with day-wise schedule and get Head HR approval

**Key Features**:
- Monthly planning with fiscal year tracking
- Day-wise training schedule with topics and faculty
- Auto-calculation of totals (trainings, participants, hours, budget)
- Head HR approval workflow
- Integration with Training Needs
- Automatic Training Event creation from approved plans

**Fields**:
- Plan details (Month, Year, From/To Dates, Status)
- Training schedule (Child table with date, time, topic, trainer, venue)
- Summary (Total trainings, participants, hours, estimated budget)
- Approval (Head HR approval with date and remarks)

**Automated Features**:
- Get approved training needs for planning
- Calculate totals automatically
- Update linked training need status to "Planned"
- Create training events from approved plan
- Month-based date range auto-population

---

### 3. Training Event (Steps 4, 5 & 6: Resource Identification, Communication & Execution)

**Purpose**: Manage actual training execution with complete details

**Key Features**:
- Linked to Training Plan and Training Need
- Comprehensive trainer details (Internal/External)
- Venue and mode management (Offline/Online/Hybrid)
- Participant management with confirmation tracking
- Three-level approval workflow (HR → WTD → VPCA)
- Attendance marking and tracking
- Budget/cost tracking per event
- Certificate issuance tracking

**Fields**:
- Event details (Topic, Description, Category, Date, Time, Duration, Status)
- Trainer details (Name, Type, Email, Phone, Organization, Qualification)
- Venue details (Venue, Address, Mode, Online Link, Department)
- Participants (Child table with attendance and feedback tracking)
- Attendance summary (Total, Present, Absent, Percentage, Average Rating)
- Budget (Trainer, Material, Travel, Accommodation, Food, Other costs)
- Approvals (HR, WTD, VPCA with dates)
- Additional info (Materials provided, Certificate issued, Conducted by)

**Automated Features**:
- Auto-calculate duration from times
- Send email invitations to participants
- Create attendance records automatically
- Mark attendance and update summary
- Send feedback requests on completion
- Schedule effectiveness evaluation (3 months later)
- Track feedback and effectiveness submission

---

### 4. Training Budget (Step 4: Budget Management)

**Purpose**: Manage training budgets with multi-level approvals

**Key Features**:
- Fiscal year and period-based budgeting
- Department and cost center allocation
- Detailed expense type breakdown
- Three-level approval workflow (HR → WTD → VPCA)
- Actual vs estimated tracking
- Variance calculation
- Budget utilization percentage

**Fields**:
- Budget details (Fiscal Year, Period, From/To Dates, Department, Cost Center, Status)
- Budget items (Child table: Expense Type, Description, Estimated, Actual, Variance)
- Summary (Total Estimated, Actual, Variance, Utilization %)
- Approvals (HR, WTD, VPCA with dates)

**Automated Features**:
- Calculate totals and variance automatically
- Update actual expenses from training events
- Check budget availability before training approval
- Budget utilization alerts
- Multi-level approval tracking

---

### 5. Training Attendance (Step 6: Attendance Tracking)

**Purpose**: Track individual employee attendance for training events

**Key Features**:
- Linked to Training Event
- Check-in/Check-out time tracking
- Actual hours attended calculation
- Multiple attendance statuses
- Training hours allocation for records
- Certificate issuance tracking

**Fields**:
- Attendance details (Training Event, Topic, Date, Employee, Department)
- Attendance status (Not Marked, Present, Absent, Partially Present, Late)
- Time tracking (Check-in, Check-out, Actual hours attended)
- Additional info (Marked by, Date, Training hours allocated, Certificate)

**Automated Features**:
- Auto-calculate actual hours from check-in/out
- Update training event participant table
- Bulk attendance marking
- Attendance summary generation

---

### 6. Training Feedback (Step 7: Feedback Collection)

**Purpose**: Collect participant feedback with reminder and escalation system

**Key Features**:
- Comprehensive 8-parameter rating system (1-5 scale)
- Detailed feedback text fields
- Reminder system for pending feedback
- Escalation to HOD after 7 days
- Feedback status tracking (Pending, Submitted, Overdue)

**Fields**:
- Feedback details (Training Event, Topic, Date, Employee, Department)
- Ratings (Overall, Content, Trainer, Materials, Venue, Duration, Organization, Applicability)
- Detailed feedback (Strengths, Areas of Improvement, Suggestions)
- Additional (Will Recommend, Knowledge Gained, Skills Improved, Expectations Met)
- Status tracking (Status, Submitted Date, Reminder Sent, Escalated to HOD)

**Automated Features**:
- Auto-set feedback status to "Submitted" on completion
- Update training event with feedback count and average rating
- Send feedback request emails after training completion
- Send reminder emails (after 2 days)
- Escalate to HOD (after 7 days)
- Calculate feedback summary and statistics

---

### 7. Training Effectiveness (Step 8: 3-Month Evaluation)

**Purpose**: Evaluate training effectiveness after 3 months with manager input

**Key Features**:
- Scheduled 3 months after training
- 8-parameter effectiveness rating by manager
- Detailed evaluation with measurable improvements
- Reminder and escalation system
- Future training needs identification

**Fields**:
- Effectiveness details (Training Event, Topic, Date, Evaluation Date, Employee, Manager)
- Evaluation ratings (Knowledge Retention, Skills Application, Performance Improvement, Behavioral Change, Impact on Work, Productivity, Quality, Confidence)
- Detailed evaluation (Practical Examples, Challenges, Support Required, Measurable Improvements, Future Needs, Recommendations)
- Manager evaluation (Rating, Comments, Evaluated By, Status)
- Reminder tracking (Reminder Sent, Escalated, Dates)

**Automated Features**:
- Auto-create evaluation records 3 months after training
- Send reminder emails to managers
- Escalate overdue evaluations to HR
- Update training event with effectiveness submission
- Calculate effectiveness summary and statistics

---

## Process Flow Implementation

### Step 1: Training Need Identification
**Doctype**: Training Need
- Inputs from Leadership, HODs & Employees
- Creates consolidated need list
- Two-level approval (HOD → HR)

### Step 2: Monthly Training Plan Preparation
**Doctype**: Training Plan
- Prepare day-wise topics & faculty
- Get approved needs from Step 1
- Create draft monthly plan

### Step 3: Plan Finalization
**Doctype**: Training Plan
- Review & approval by Head HR
- Finalized monthly plan
- Update need status to "Planned"

### Step 4: Training Resource Identification & Approval
**Doctypes**: Training Event + Training Budget
- Select trainer, venue, participants
- Cost approval workflow: HR → WTD → VPCA
- Budget availability check

### Step 5: Communication to Participants
**Doctype**: Training Event
- Send topic, date, time, venue via email
- Confirmation tracking
- Online meeting links for virtual training

### Step 6: Training Execution
**Doctypes**: Training Event + Training Attendance
- Conduct program
- Mark attendance with check-in/out
- Record details and costs

### Step 7: Training Feedback
**Doctype**: Training Feedback
- Collect participant feedback automatically
- Send reminders for pending feedback
- Escalate to HOD if not submitted

### Step 8: Training Effectiveness Evaluation
**Doctype**: Training Effectiveness
- Auto-schedule after 3 months
- Manager evaluates employee improvement
- Send reminders for pending evaluations
- Escalate to HR if overdue

### Step 9: Monthly MIS Generation
**Reports**: 4 comprehensive reports
- Auto-generate reports
- Plan vs Actual comparison
- Man-hours tracking
- Need vs Fulfilment analysis
- Budget utilization

---

## MIS Reports Details

### 1. Training Plan vs Actual Report

**Purpose**: Compare planned trainings with actual execution

**Columns**:
- Training Plan, Month, Year
- Training Topic
- Planned Date vs Actual Date
- Planned Participants vs Actual Participants
- Attendance Percentage
- Status (Completed, Cancelled, Not Conducted)
- Variance in Days

**Filters**:
- Training Plan, Year, Month
- Date Range
- Department

### 2. Training Man Hours Report

**Purpose**: Track training hours invested

**Views**:
- By Employee: Total trainings, hours, average
- By Department: Employee count, trainings, hours
- By Training: Participants, man-hours, average

**Features**:
- Visual charts (bar chart)
- Multiple grouping options
- Date range filtering

**Filters**:
- Date Range
- Group By (Employee/Department/Training)
- Employee, Department, Training Event

### 3. Training Need vs Fulfilment Report

**Purpose**: Monitor training needs from identification to completion

**Tracking**:
- Need details and priority
- Training execution
- Attendance status
- Feedback rating
- Effectiveness rating
- Fulfilment status (Fully/Partially/Pending/Not Fulfilled)
- Days to fulfil

**Features**:
- Donut chart showing fulfilment status distribution
- Summary with fulfilment rate percentage
- Complete journey tracking

**Filters**:
- Date Range
- Employee, Department
- Priority, Category
- Fulfilment Status

### 4. Training Budget Utilization Report

**Purpose**: Track budget allocation and spending

**Columns**:
- Budget ID, Fiscal Year, Department
- Period and Date Range
- Estimated Budget vs Actual Spent
- Variance and Utilization %
- Remaining Budget
- Status

**Features**:
- Bar chart comparing estimated vs actual
- Summary with total budget, spent, remaining
- Over/under budget count
- Average utilization percentage

**Filters**:
- Fiscal Year, Department
- Date Range
- Status

---

## Automation Features

### Email Notifications
1. **Training Invitation**: Sent when training event is submitted
2. **Feedback Request**: Sent when training is completed
3. **Feedback Reminder**: Sent after 2 days if not submitted
4. **Feedback Escalation**: Sent to HOD after 7 days
5. **Effectiveness Request**: Sent to manager for evaluation
6. **Effectiveness Reminder**: Sent for pending evaluations
7. **Effectiveness Escalation**: Sent to HR for overdue evaluations

### Scheduled Tasks (To be configured in hooks.py)
```python
scheduler_events = {
    "daily": [
        "peoplenext.peoplenext.doctype.training_feedback.training_feedback.send_feedback_reminders",
        "peoplenext.peoplenext.doctype.training_effectiveness.training_effectiveness.send_effectiveness_reminders"
    ],
    "weekly": [
        "peoplenext.peoplenext.doctype.training_feedback.training_feedback.escalate_pending_feedback",
        "peoplenext.peoplenext.doctype.training_effectiveness.training_effectiveness.escalate_pending_evaluations",
        "peoplenext.peoplenext.doctype.training_effectiveness.training_effectiveness.create_effectiveness_evaluations"
    ]
}
```

### Auto-calculations
- Training duration from time slots
- Budget totals and variance
- Attendance percentages
- Average ratings
- Man-hours calculations
- Utilization percentages

### Status Updates
- Training Need: Draft → Pending HOD → Pending HR → Approved → Planned → Completed
- Training Plan: Draft → Pending Approval → Approved → In Progress → Completed
- Training Event: Scheduled → Communicated → In Progress → Completed
- Feedback: Pending → Submitted → Overdue
- Effectiveness: Pending → In Progress → Completed → Overdue
- Budget: Draft → Pending Approval → Approved → Active → Closed

---

## Permissions and Roles

### System Manager
- Full access to all doctypes
- Can create, read, update, delete, submit

### HR Manager
- Full access to all training doctypes
- Can approve at all levels
- Can submit documents
- Access to all reports

### HR User
- Can create and edit training records
- Cannot submit without approval
- Read-only access to budgets
- Access to reports

### Employee
- Can create Training Needs
- Can view their training events
- Can submit Feedback
- Can provide self-evaluation for Effectiveness
- Read-only access to their records

---

## Installation and Setup

### 1. Install the Module
The module is already created in the PeopleNext app. To install:

```bash
cd /path/to/frappe-bench
bench --site [your-site] migrate
bench --site [your-site] clear-cache
bench restart
```

### 2. Configure Scheduled Tasks
Add the following to `peoplenext/hooks.py`:

```python
scheduler_events = {
    "daily": [
        "peoplenext.peoplenext.doctype.training_feedback.training_feedback.send_feedback_reminders",
        "peoplenext.peoplenext.doctype.training_effectiveness.training_effectiveness.send_effectiveness_reminders"
    ],
    "weekly": [
        "peoplenext.peoplenext.doctype.training_feedback.training_feedback.escalate_pending_feedback",
        "peoplenext.peoplenext.doctype.training_effectiveness.training_effectiveness.escalate_pending_evaluations",
        "peoplenext.peoplenext.doctype.training_effectiveness.training_effectiveness.create_effectiveness_evaluations"
    ]
}
```

### 3. Set Up Email
Configure email settings in Frappe for automated notifications

### 4. Create Master Data
- Set up Departments
- Create Fiscal Years
- Set up Cost Centers
- Configure user roles

---

## Usage Workflow

### For Employees
1. Create Training Need for yourself or team
2. Wait for HOD approval
3. Receive training invitation email
4. Attend training
5. Submit feedback after training
6. Participate in effectiveness evaluation

### For HOD
1. Review and approve Training Needs
2. Monitor department training requirements
3. Follow up on pending feedback escalations

### For HR Team
1. Review and approve Training Needs
2. Create Monthly Training Plans from approved needs
3. Get Head HR approval for plans
4. Create Training Events from approved plans
5. Get multi-level approvals (HR → WTD → VPCA)
6. Submit events to send invitations
7. Mark attendance during training
8. Complete training to trigger feedback
9. Monitor feedback and effectiveness completion
10. Generate MIS reports monthly

### For Managers
1. Receive effectiveness evaluation requests
2. Evaluate employee performance after 3 months
3. Provide detailed feedback on improvements

---

## API Methods

### Training Need
- `approve_training_need(docname, approval_type)` - Approve by HOD or HR
- `reject_training_need(docname, reason)` - Reject with reason
- `get_consolidated_needs(filters)` - Get approved needs for planning

### Training Plan
- `approve_training_plan(docname)` - Approve by Head HR
- `get_approved_training_needs(from_date, to_date)` - Get needs for planning
- `create_training_events_from_plan(plan_name)` - Auto-create events

### Training Event
- `approve_training_event(docname, approval_type)` - Approve by HR/WTD/VPCA
- `mark_attendance(docname)` - Mark attendance for all
- `complete_training(docname)` - Complete and send feedback requests
- `get_pending_feedback_participants(docname)` - Get pending feedback list

### Training Attendance
- `mark_bulk_attendance(training_event, attendance_data)` - Bulk mark
- `get_training_attendance_summary(filters)` - Get summary

### Training Feedback
- `send_feedback_reminders()` - Send reminders (daily)
- `escalate_pending_feedback()` - Escalate to HOD (weekly)
- `get_feedback_summary(training_event)` - Get summary

### Training Effectiveness
- `create_effectiveness_evaluations()` - Create after 3 months (weekly)
- `send_effectiveness_reminders()` - Send reminders (daily)
- `escalate_pending_evaluations()` - Escalate to HR (weekly)
- `get_effectiveness_summary(training_event)` - Get summary

### Training Budget
- `approve_training_budget(docname, approval_type)` - Approve by HR/WTD/VPCA
- `update_actual_expenses(budget_name)` - Update from events
- `check_budget_availability(amount, department, fiscal_year)` - Check availability
- `get_budget_utilization_report(filters)` - Get report

---

## Best Practices

1. **Training Need Identification**
   - Identify needs early (6 months in advance)
   - Prioritize based on business impact
   - Include clear justification

2. **Training Planning**
   - Plan monthly in advance
   - Consider employee availability
   - Balance internal and external training

3. **Budget Management**
   - Set realistic budgets
   - Monitor utilization monthly
   - Get approvals before commitment

4. **Attendance Tracking**
   - Mark attendance immediately
   - Use check-in/out for accuracy
   - Issue certificates promptly

5. **Feedback Collection**
   - Send requests immediately after training
   - Follow up on pending feedback
   - Use feedback for improvement

6. **Effectiveness Evaluation**
   - Schedule exactly 3 months after
   - Provide detailed measurable data
   - Link to performance improvements

7. **MIS Reporting**
   - Generate reports monthly
   - Share with leadership
   - Use for decision-making

---

## Support and Maintenance

### Common Issues

1. **Feedback not sending**: Check email configuration
2. **Reports not loading**: Check database permissions
3. **Approvals not working**: Verify user roles
4. **Scheduled tasks not running**: Check scheduler configuration

### Maintenance Tasks

1. Archive old training records annually
2. Clean up draft records periodically
3. Review and update training categories
4. Monitor budget utilization
5. Review effectiveness evaluation results

---

## Future Enhancements

1. Integration with Learning Management System (LMS)
2. Mobile app for attendance and feedback
3. AI-based training need prediction
4. Advanced analytics and dashboards
5. Certificate generation automation
6. Training catalog and booking system
7. Vendor management for external trainers
8. Training material repository
9. Competency mapping integration
10. ROI calculation for training investments

---

## Summary

This comprehensive Training Management System covers all 9 steps of the SPIC Training Process Flow:

✅ Step 1: Training Need Identification - Complete
✅ Step 2: Monthly Training Plan Preparation - Complete
✅ Step 3: Plan Finalization - Complete
✅ Step 4: Training Resource Identification & Approval - Complete
✅ Step 5: Communication to Participants - Complete
✅ Step 6: Training Execution - Complete
✅ Step 7: Training Feedback - Complete with Reminders & Escalation
✅ Step 8: Training Effectiveness Evaluation - Complete with 3-month schedule
✅ Step 9: Monthly MIS Generation - 4 comprehensive reports

**Total Components Created**:
- 8 Core Doctypes
- 3 Child Table Doctypes
- 4 MIS Reports (Script Reports)
- 30+ API Methods
- Complete automation with email notifications
- Multi-level approval workflows (HR → WTD → VPCA)
- Comprehensive tracking from need to effectiveness

The system is production-ready and follows Frappe framework best practices!

---

**Developed By**: Digifyme Tech Solutions Pvt Ltd
**Module**: PeopleNext HRMS
**Date**: November 5, 2025
**Version**: 1.0


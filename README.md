# TandeMotion - https://tandemotion.onrender.com

**A Django web application for managing sports training, connecting coaches and athletes, organizing assignments and competitions, and tracking athletic progress through reflections and feedback.**

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Technologies Used](#2-technologies-used)
3. [Installation Instructions](#3-installation-instructions)
4. [Usage Examples](#4-usage-examples)
5. [Features and Functionality](#5-features-and-functionality)
6. [Asynchronous Processing and Notifications](#6-asynchronous-processing-and-notifications)
7. [REST API](#7-rest-api)
8. [Deployment](#8-deployment)
9. [Future Improvements](#9-future-improvements)

---

## 1. Project Overview

TandeMotion is an individual Django project developed for the SoftUni Django Advanced course.

Its purpose is to provide a centralized platform for managing sports training activities and improving communication between coaches and athletes.

The application allows coaches to organize training sessions, manage athletes, create assignments, provide feedback, and monitor athlete progress. Athletes can manage their profiles, view upcoming training sessions, complete assignments, participate in competitions, and record personal reflections about their training experiences.

TandeMotion follows the Django Model-View-Template (MVT) architectural pattern and uses a modular structure with separate Django applications responsible for different areas of functionality.

The application is deployed on Render.

## 2. Technologies Used

### Backend
- Python
- Django 6.1
- Django REST Framework
- Celery for asynchronous task processing
- Redis-compatible message broker

### Frontend
- HTML5
- CSS3
- Django Template Language
- Reusable templates and template inheritance

### Database and Storage
- PostgreSQL (Neon)
- Django ORM
- dj-database-url
- Cloudinary for media file storage
- WhiteNoise for static file serving

### Deployment and Configuration
- Render
- Environment variables using `python-dotenv`
- Git and GitHub

## 3. Installation Instructions

### Prerequisites

- Python
- pip
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/DeyaVeleva/tandemotion.git
cd tandemotion
```

### Step 2: Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file based on `.env.example`.

Configure the required environment variables:

- `SECRET_KEY`
- `DEBUG`
- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- `DATABASE_URL`
- `CELERY_BROKER_URL`
- `CLOUDINARY_CLOUD_NAME`
- `CLOUDINARY_API_KEY`
- `CLOUDINARY_API_SECRET`

Never commit real credentials or secret keys to the repository.

### Step 5: Apply database migrations

```bash
python manage.py migrate
```

### Step 6: Run the development server

```bash
python manage.py runserver
```

Open:

`http://127.0.0.1:8000/`

### Step 7: Run project checks

```bash
python manage.py check
```

## 4. Usage Examples

After accessing the application, users can navigate through the available sections depending on their assigned role.

### Profile Management

Users can register, authenticate and maintain their profiles.

The application distinguishes between coaches and athletes, providing role-specific functionality and dashboards.

### Training Management

Coaches can create and manage training sessions by specifying:
- Training title and description.
- Date and starting time.
- Duration/end time.
- Location.
- Training type.
- Assigned coaches and athletes.

Athletes can view their upcoming training sessions.

### Assignment Management

Coaches can create assignments, provide descriptions, set deadlines and assign them to athletes.

Athletes can access their assignments and mark them as completed.

Coaches can monitor individual completion progress.

### Competitions

Coaches can organize competitions, specify relevant information and associate participating athletes.

### Reflections and Feedback

Athletes can create reflections about their training sessions and competitions.

Coaches can review these reflections and provide feedback to help athletes evaluate their performance and progress.

### Notifications

The application includes an internal messaging system that allows athletes to receive notifications related to training reminders and coaching feedback.

## 5. Features and Functionality

### User Management and Authentication
- Custom Django User model extending Django's authentication system.
- User registration and login.
- Coach and Athlete groups.
- Role-based access control.
- Separate dashboards and functionality for different user roles.
- Protected views using authentication and permission mixins.

### Training Management
- Create, view, update and delete training sessions.
- Assign multiple coaches and athletes.
- Organize training information.
- Track training completion.
- Record athlete attendance.

### Assignment Management
- Coach-created assignments.
- Assignment deadlines.
- Assignment distribution to multiple athletes.
- Individual assignment completion tracking.
- Coach overview of athlete completion progress.

### Competition Management
- Create and manage competitions.
- Associate coaches and athletes with competitions.
- Store competition information.

### Athlete Reflections
- Create reflections associated with training sessions or competitions.
- Edit and delete personal reflections.
- Allow coaches to review reflections from their athletes.

### Coaching Feedback
- Coaches can provide feedback on athlete reflections.
- Athletes can access feedback from their coaches.
- Feedback is associated with the relevant athlete and reflection.

### Internal Notifications
- Database-backed messaging system.
- Training reminder notifications.
- Feedback notification functionality.
- Notifications associated with athletes and coaches.

### Forms and Validation
- Django ModelForms.
- Custom validation.
- Date and time validation.
- Media file handling.
- Custom error messages and form widgets.

### User Interface
- Role-specific dashboards.
- Reusable templates and template inheritance.
- Dynamic content.
- Navigation between application sections.

### Database Design
- ForeignKey relationships.
- ManyToMany relationships.
- OneToOne relationships.
- Database constraints and model validation.
- Django ORM queries and annotations.

## 6. Asynchronous Processing and Notifications

TandeMotion includes Celery task definitions for background processing.

The application separates notification-related operations from the main application logic using reusable Celery tasks.

### Implemented tasks

**Training reminders**

The `send_training_reminder` task creates an internal notification for athletes associated with a training session.

The `schedule_training_reminders` task identifies training sessions scheduled approximately 23–24 hours ahead and queues reminder tasks.

**Feedback notifications**

The `send_feedback_notification` task creates an internal notification when a coach submits feedback for an athlete.

The feedback notification is queued after the database transaction has been committed.

### Current implementation status

Celery task definitions are implemented, but a separate Celery worker and scheduler have not yet been configured and deployed.

Consequently, background tasks require a running worker and an appropriate scheduler to execute automatically in production.

## 7. REST API

TandeMotion includes a REST API implemented using Django REST Framework.

The API uses:
- Serializers for converting model instances into API representations.
- Class-based API views.
- Custom permission classes.
- Django authentication and access control.

The API provides an additional interface for accessing application data.

## 8. Deployment

TandeMotion is deployed on **Render**.

The production configuration uses environment variables to separate sensitive credentials and deployment-specific settings from application code.

Deployment-related functionality includes:

- Environment-based Django configuration.
- Database connection through `DATABASE_URL`.
- HTTPS-aware session and CSRF cookie security.
- Cloudinary media storage.
- WhiteNoise static file serving.
- Production host and CSRF trusted-origin configuration.

Celery workers and periodic task scheduling are potential additions to the current deployment.

## 9. Future Improvements

Potential improvements for TandeMotion include:

- Adding User Account Management and Settings.
- Deploying a dedicated Celery worker and scheduler for automatic background task execution.
- Expanding notification functionality.
- Improving athlete progress tracking and statistics.
- Adding more advanced filtering and searching.
- Expanding REST API endpoints and automated API tests.
- Improving reporting and training analytics.
- Adding more detailed competition performance tracking.
- Expanding automated testing and deployment monitoring.

---

**TandeMotion** aims to provide an organized and interactive environment where coaches and athletes can manage training activities, communicate effectively, and monitor athletic development.

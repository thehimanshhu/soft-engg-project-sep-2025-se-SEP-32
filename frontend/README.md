```
src/
├── assets/              # Static assets (images, icons)
├── components/          # Reusable UI components
│   ├── common/          # Shared components (e.g., ApplicantCard, TicketList)
│   ├── forms/           # Form-specific components (e.g., JobForm, ApplicationForm)
│   └── ui/              # UI library components (e.g., RosterCalendar, ClassificationBadge)
├── layouts/             # Layout components (AppLayout, PublicLayout)
├── router/
│   └── index.js         # Vue Router configuration
├── stores/              # Pinia stores
│   └── index.js         # Pinia store setup
├── views/               # Page components (lazy-loaded)
│   ├── auth/
│   │   └── AuthLogin.vue
│   ├── hr/
│   │   ├── CreateJob.vue
│   │   ├── Dashboard.vue
│   │   ├── HrInterviewList.vue
│   │   ├── HrJobList.vue
│   │   ├── InterviewInvites.vue
│   │   └── JobApplicants.vue
│   ├── applicant/
│   │   ├── ApplyForm.vue
│   │   ├── JobDetail.vue
│   │   └── JobList.vue
│   ├── support/
│   │   ├── Dashboard.vue
│   │   └── TicketDetail.vue
│   ├── HomePage.vue
│   └── NotFound.vue
├── App.vue
└── main.js
```

## Architecture Overview

### Routing and Layouts

- **Public Routes** (using `PublicLayout.vue`): `/`, `/jobs`, `/jobs/:id`, `/apply/:id` - Accessible without authentication for job applicants.
- **Protected Routes** (using `AppLayout.vue` under `/app`): Role-based dashboards and features for HR (`/app/hr/*`), Support (`/app/support/*`).
- Meta fields control access: `requiresAuth` and `role` (hr, support).
- Navigation guards redirect based on auth status and role.

### Component Hierarchy

Components are organized by usage and follow a hierarchical structure within views. Routes are attached to views for navigation context:

- **HR Stories**:

  - `/app/hr/dashboard` (Dashboard.vue) - HR overview
  - `/app/hr/jobs` (HrJobList.vue) - Lists jobs, links to create and applicants
  - `/app/hr/jobs/create` (CreateJob.vue) → JobForm.vue, JDGenerator.vue, PreviewJD.vue
  - `/app/hr/jobs/:id/applicants` (JobApplicants.vue) → FilterBar.vue, ApplicantList.vue (→ ApplicantCard.vue), MatchDetails.vue
  - `/app/hr/jobs/:id/interviews` (HrInterviewList.vue) → RosterCalendar.vue, InterviewForm.vue, ConflictChecker.vue
  - `/app/hr/interviews/invites` (InterviewInvites.vue) → InviteForm.vue, CalendarIntegration.vue, EmailPreview.vue, NotificationStatus.vue

- **Applicant Stories**:

  - `/` (HomePage.vue) - Landing page
  - `/jobs` (JobList.vue) - Public job listings
  - `/jobs/:id` (JobDetail.vue) - Job details
  - `/apply/:id` (ApplyForm.vue) → ResumeUploader.vue, ApplicationForm.vue, ParserResults.vue

- **Support Stories**:
  - `/app/support/dashboard` (Dashboard.vue) → TicketList.vue (→ ClassificationBadge.vue), TicketDetail.vue, ReplyForm.vue, AutoClassify.vue
  - `/app/support/tickets/:id` (TicketDetail.vue) - Individual ticket view

Shared components in `common/` are reused across roles. Forms in `forms/` handle data input. UI in `ui/` provide interactive elements like calendars.

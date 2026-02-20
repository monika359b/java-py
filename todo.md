# 2.9 University Project Collaboration Platform — TODO

## Problem statement
Develop a centralized platform for collaborative student projects across institutions.

## Goal
Enable students/faculty/mentors from different institutions to collaborate via a unified system with:
- project creation
- mentor reviews
- milestone tracking
- document sharing
- improved visibility/coordination

---

## MVP (Phase 1) — Must have
### Auth & Roles
- [ ] Sign up / login / logout
- [ ] Roles: `student`, `mentor`, `faculty/admin`
- [ ] Institution field for users (college/university)
- [ ] Basic profile: name, email, institution, skills/interests

### Projects
- [ ] Create project (title, description, tags, institution(s), visibility)
- [ ] Invite members by email / accept invite
- [ ] Roles within project: owner, member, mentor (optional)
- [ ] Project listing + search/filter by tags/institution

### Milestones / Tasks
- [ ] Create milestones (title, due date, status)
- [ ] Track progress: `todo / in-progress / done`
- [ ] Simple activity log (who created/updated milestone)

### Mentor Reviews
- [ ] Request review for a milestone
- [ ] Mentor comment + approve/request-changes
- [ ] Revision history for review comments

### Document Sharing (simple)
- [ ] Upload/download files per project (limit types/size)
- [ ] Link documents to milestones (optional)
- [ ] Basic permissions: only project members can access

### Notifications (minimal)
- [ ] In-app notifications for invites, review requests, mentor comments

---

## Phase 2 — Should have
- [ ] Team chat per project (or comments thread per milestone)
- [ ] Versioned docs / Google Drive links integration
- [ ] Calendar view for milestone deadlines
- [ ] Public project showcase page (opt-in)
- [ ] Mentor discovery (search mentors by expertise)
- [ ] Analytics dashboard (active projects, completion rate)

---

## Phase 3 — Nice to have
- [ ] Cross-institution “project marketplace”
- [ ] Plagiarism / similarity checks for documents (optional)
- [ ] Rubrics for mentor evaluation + scoring
- [ ] Integrations: GitHub repo linking, CI status, issue sync
- [ ] Mobile-friendly PWA

---

## Data model (draft)
- [ ] User(id, name, email, role, institution, skills, created_at)
- [ ] Institution(id, name, domain)
- [ ] Project(id, title, description, tags, visibility, created_by, created_at)
- [ ] ProjectMember(id, project_id, user_id, role, joined_at)
- [ ] Invite(id, project_id, email, token, status, expires_at)
- [ ] Milestone(id, project_id, title, description, due_date, status)
- [ ] Review(id, milestone_id, requested_by, mentor_id, status, created_at)
- [ ] ReviewComment(id, review_id, author_id, comment, created_at)
- [ ] Document(id, project_id, milestone_id?, filename, url/path, uploaded_by, created_at)
- [ ] Notification(id, user_id, type, payload_json, read_at, created_at)

---

## API endpoints (draft)
- [ ] POST /auth/register, POST /auth/login
- [ ] GET /projects, POST /projects, GET /projects/:id
- [ ] POST /projects/:id/invite, POST /invites/:token/accept
- [ ] POST /projects/:id/milestones, PATCH /milestones/:id
- [ ] POST /milestones/:id/reviews/request
- [ ] POST /reviews/:id/comment, PATCH /reviews/:id (approve/changes)
- [ ] POST /projects/:id/documents, GET /documents/:id

---

## Implementation checklist
### Backend
- [ ] Flask blueprint per domain: auth/projects/milestones/reviews/documents
- [ ] Validation + consistent error responses
- [ ] DB migrations (Alembic)
- [ ] File storage strategy (local for dev, S3-compatible later)

### Frontend
- [ ] Pages: login, dashboard, project details, milestone board, documents
- [ ] Basic UI for mentor review flow

### Testing & Quality
- [ ] Unit tests for models/services
- [ ] API tests (happy paths + permissions)
- [ ] Seed script for fake users/projects/milestones

### Deployment
- [ ] `.env` for secrets
- [ ] Production config (no debug, proper logging)
- [ ] Containerize (optional): Docker + docker-compose

---
## First milestone
- [ ] Implement Auth + Projects CRUD + Project membership/invites
- [ ] Minimal UI: project list + project create + invite accept

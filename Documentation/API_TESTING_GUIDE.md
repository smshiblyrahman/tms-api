# 🧪 API Testing Guide: Task Management System

This guide provides detailed examples on how to test the Task Management API using `curl` commands and the interactive Swagger UI (`/docs`).

## 1. Prerequisites

- The API must be running. Follow the [QUICK_START.md](Documentation/QUICK_START.md) guide.
- You will need an authentication token for most protected endpoints. Complete the login step first.

## 2. Interactive Swagger UI (`/docs`)

The easiest way to test the API is through the interactive documentation available at [http://localhost:8000/docs](http://localhost:8000/docs).

1. **Authorize**: Click the "Authorize" button at the top right. For JWT (Bearer) authentication, enter `Bearer YOUR_JWT_TOKEN_HERE` (replace `YOUR_JWT_TOKEN_HERE` with the token obtained from the login endpoint).
2. **Explore Endpoints**: Expand each endpoint to see its details, expected request body, and possible responses.
3. **Try it out**: Click "Try it out", fill in the parameters/request body, and click "Execute" to send a request.

## 3. Using `curl` for API Testing

### 3.1. Authentication

#### 3.1.1. User Registration (Admin)

First, register an admin user. This user will have the `admin` role by default if `is_admin` is true.

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
-H "Content-Type: application/json" \
-d '{ "email": "admin@example.com", "password": "admin", "full_name": "Admin User", "is_admin": true }'
```

#### 3.1.2. User Registration (Regular User)

Register a regular user who will have the `member` role by default.

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
-H "Content-Type: application/json" \
-d '{ "email": "user@example.com", "password": "password", "full_name": "Regular User" }'
```

#### 3.1.3. User Login

Login to get your JWT token. Replace `user@example.com` and `password` with your registered user's credentials.

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
-H "Content-Type: application/json" \
-d '{ "email": "admin@example.com", "password": "admin" }'

# Expected Output (save the access_token):
# {"access_token":"eyJ...", "token_type":"bearer"}
```

**IMPORTANT**: Save the `access_token` from the login response. You'll need it for subsequent authenticated requests.

#### 3.1.4. Get Current User Info

Use the obtained token to get information about the current user.

```bash
ACCESS_TOKEN="YOUR_JWT_TOKEN_HERE" # Replace with your token
curl -X GET "http://localhost:8000/api/v1/auth/me" \
-H "Authorization: Bearer $ACCESS_TOKEN"
```

### 3.2. User Management (Admin Only)

Only Admin users can manage other users.

#### 3.2.1. List All Users

```bash
ACCESS_TOKEN="YOUR_ADMIN_JWT_TOKEN_HERE" # Replace with admin token
curl -X GET "http://localhost:8000/api/v1/users/" \
-H "Authorization: Bearer $ACCESS_TOKEN"
```

#### 3.2.2. Update User (e.g., change role)

To get the user ID, first list all users (3.2.1).

```bash
USER_ID="<user-id>" # Replace with the user's ID
ACCESS_TOKEN="YOUR_ADMIN_JWT_TOKEN_HERE"
curl -X PUT "http://localhost:8000/api/v1/users/$USER_ID" \
-H "Authorization: Bearer $ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{ "full_name": "Updated Name", "role": "manager" }'
```

#### 3.2.3. Delete User

```bash
USER_ID="<user-id>" # Replace with the user's ID
ACCESS_TOKEN="YOUR_ADMIN_JWT_TOKEN_HERE"
curl -X DELETE "http://localhost:8000/api/v1/users/$USER_ID" \
-H "Authorization: Bearer $ACCESS_TOKEN"
```

### 3.3. Team Management

#### 3.3.1. Create Team (Admin/Manager)

```bash
ACCESS_TOKEN="YOUR_ADMIN_JWT_TOKEN_HERE" # Or manager token
curl -X POST "http://localhost:8000/api/v1/teams/" \
-H "Authorization: Bearer $ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{ "name": "Development Team", "description": "Team for software development" }'

# Save the team_id from the response
```

#### 3.3.2. List Teams

```bash
ACCESS_TOKEN="YOUR_JWT_TOKEN_HERE"
curl -X GET "http://localhost:8000/api/v1/teams/" \
-H "Authorization: Bearer $ACCESS_TOKEN"
```

#### 3.3.3. Add Member to Team (Admin/Manager)

To get the user ID and team ID, list users (3.2.1) and teams (3.3.2).

```bash
TEAM_ID="<team-id>" # Replace with the team's ID
USER_TO_ADD_ID="<user-id>" # Replace with the user to add
ACCESS_TOKEN="YOUR_ADMIN_JWT_TOKEN_HERE"
curl -X POST "http://localhost:8000/api/v1/teams/$TEAM_ID/members" \
-H "Authorization: Bearer $ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{ "user_id": "$USER_TO_ADD_ID" }'
```

#### 3.3.4. Remove Member from Team (Admin/Manager)

```bash
TEAM_ID="<team-id>" # Replace with the team's ID
USER_TO_REMOVE_ID="<user-id>" # Replace with the user to remove
ACCESS_TOKEN="YOUR_ADMIN_JWT_TOKEN_HERE"
curl -X DELETE "http://localhost:8000/api/v1/teams/$TEAM_ID/members/$USER_TO_REMOVE_ID" \
-H "Authorization: Bearer $ACCESS_TOKEN"
```

### 3.4. Task Management

#### 3.4.1. Create Task (Admin/Manager)

```bash
TEAM_ID="<team-id>" # Replace with a valid team ID
ACCESS_TOKEN="YOUR_ADMIN_JWT_TOKEN_HERE"
curl -X POST "http://localhost:8000/api/v1/tasks/" \
-H "Authorization: Bearer $ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{ "title": "Implement User Login", "description": "Develop the user authentication endpoint", "priority": "high", "status": "todo", "deadline": "2026-03-15T10:00:00Z", "team_id": "$TEAM_ID" }'

# Save the task_id from the response
```

#### 3.4.2. List Tasks with Filters

```bash
ACCESS_TOKEN="YOUR_JWT_TOKEN_HERE"
curl -X GET "http://localhost:8000/api/v1/tasks/?status=todo&priority=high" \
-H "Authorization: Bearer $ACCESS_TOKEN"

# More filters: assignee_id, team_id, start_date, end_date
```

#### 3.4.3. Update Task

```bash
TASK_ID="<task-id>" # Replace with the task's ID
ACCESS_TOKEN="YOUR_ADMIN_JWT_TOKEN_HERE"
curl -X PUT "http://localhost:8000/api/v1/tasks/$TASK_ID" \
-H "Authorization: Bearer $ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{ "title": "Implement User Logout", "description": "Develop the user logout endpoint", "priority": "medium" }'
```

#### 3.4.4. Update Task Status

```bash
TASK_ID="<task-id>" # Replace with the task's ID
ACCESS_TOKEN="YOUR_JWT_TOKEN_HERE" # Any role can update their own task status
curl -X PATCH "http://localhost:8000/api/v1/tasks/$TASK_ID/status" \
-H "Authorization: Bearer $ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{ "status": "in_progress" }'
```

#### 3.4.5. Assign Task to User (Admin/Manager)

```bash
TASK_ID="<task-id>" # Replace with the task's ID
ASSIGNEE_ID="<user-id>" # Replace with the user to assign
ACCESS_TOKEN="YOUR_ADMIN_JWT_TOKEN_HERE"
curl -X PATCH "http://localhost:8000/api/v1/tasks/$TASK_ID/assign" \
-H "Authorization: Bearer $ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{ "assignee_id": "$ASSIGNEE_ID" }'
```

This guide covers the most common API interactions. For full details on all possible fields and operations, refer to the interactive Swagger UI.

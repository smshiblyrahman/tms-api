from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.models.user import User
from app.models.team import Team
from app.models.task import TaskStatus, TaskPriority, Task

# Helper to create a team for tasks
def create_test_team(client: TestClient, admin_token: str, team_name: str):
    response = client.post(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": team_name,
            "description": f"{team_name} description"
        }
    )
    assert response.status_code == 201
    return response.json()["id"]

def test_create_task_as_manager(client: TestClient, manager_token: str, admin_token: str, get_manager_user: User, db_session: Session):
    team_id = create_test_team(client, admin_token, "Test Team for Task")
    
    response = client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {manager_token}"
        },
        json={
            "title": "Manager Task",
            "description": "Task created by manager",
            "team_id": team_id,
            "priority": "high",
            "status": "todo",
            "deadline": (datetime.now() + timedelta(days=7)).isoformat()
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Manager Task"
    assert data["creator_id"] == get_manager_user.id
    assert data["team"]["id"] == team_id

def test_create_task_invalid_team(client: TestClient, admin_token: str):
    response = client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Task for Invalid Team",
            "description": "Description",
            "team_id": "non_existent_team",
            "priority": "medium",
            "status": "todo"
        }
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Team not found"

def test_read_tasks_as_admin(client: TestClient, admin_token: str, db_session: Session):
    team_id = create_test_team(client, admin_token, "Tasks Admin Team")
    client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Admin Task 1",
            "description": "Desc",
            "team_id": team_id,
            "priority": "low",
            "status": "todo"
        }
    )
    response = client.get(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert any(task["title"] == "Admin Task 1" for task in data)

def test_read_tasks_filter_by_status(client: TestClient, admin_token: str, db_session: Session):
    team_id = create_test_team(client, admin_token, "Status Filter Team")
    client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Task Done",
            "description": "",
            "team_id": team_id,
            "status": "done"
        }
    )
    client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Task Todo",
            "description": "",
            "team_id": team_id,
            "status": "todo"
        }
    )

    response = client.get(
        "/api/v1/tasks/?status=done",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert all(task["status"] == "done" for task in data)
    assert any(task["title"] == "Task Done" for task in data)
    assert not any(task["title"] == "Task Todo" for task in data)

def test_read_tasks_as_member_restricted_view(client: TestClient, admin_token: str, member_token: str, get_admin_user: User, get_member_user: User, db_session: Session):
    team_id_1 = create_test_team(client, admin_token, "Member Accessible Team")
    team_id_2 = create_test_team(client, admin_token, "Member Inaccessible Team")

    # Add member to team_id_1
    client.post(
        f"/api/v1/teams/{team_id_1}/members",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "user_id": get_member_user.id
        }
    )

    # Task in accessible team, assigned to member
    task_assigned_to_member_id = client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Task 1 for Member (Assigned)",
            "description": "",
            "team_id": team_id_1,
            "assignee_id": get_member_user.id,
            "status": "todo"
        }
    ).json()["id"]

    # Task in accessible team, not assigned to member
    task_in_team_id = client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Task 2 in Member Team",
            "description": "",
            "team_id": team_id_1,
            "status": "in_progress"
        }
    ).json()["id"]

    # Task in inaccessible team
    task_in_inaccessible_team_id = client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Task 3 for Other Team",
            "description": "",
            "team_id": team_id_2,
            "status": "done"
        }
    ).json()["id"]
    
    # Task created by member
    task_created_by_member_id = client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {member_token}"
        },
        json={
            "title": "Task created by member",
            "description": "",
            "team_id": team_id_1,
            "status": "todo"
        }
    ).json()["id"]

    response = client.get(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {member_token}"
        }
    )
    assert response.status_code == 200
    data = response.json()
    task_ids = {task["id"] for task in data}
    
    assert task_assigned_to_member_id in task_ids
    assert task_in_team_id in task_ids
    assert task_created_by_member_id in task_ids
    assert task_in_inaccessible_team_id not in task_ids

def test_update_task_status_as_assignee(client: TestClient, admin_token: str, member_token: str, get_admin_user: User, get_member_user: User, db_session: Session):
    team_id = create_test_team(client, admin_token, "Update Status Team")
    task_id = client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Task to Update",
            "description": "",
            "team_id": team_id,
            "assignee_id": get_member_user.id,
            "status": "todo"
        }
    ).json()["id"]

    response = client.patch(
        f"/api/v1/tasks/{task_id}/status",
        headers={
            "Authorization": f"Bearer {member_token}"
        },
        json={
            "status": "in_progress"
        }
    )
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"

def test_update_task_status_as_non_assignee_member_forbidden(client: TestClient, admin_token: str, member_token: str, get_admin_user: User, get_manager_user: User, db_session: Session):
    team_id = create_test_team(client, admin_token, "Forbidden Status Update Team")
    task_id = client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Another Task to Update",
            "description": "",
            "team_id": team_id,
            "assignee_id": get_manager_user.id, # Assigned to manager
            "status": "todo"
        }
    ).json()["id"]

    response = client.patch(
        f"/api/v1/tasks/{task_id}/status",
        headers={
            "Authorization": f"Bearer {member_token}"
        },
        json={
            "status": "in_progress"
        }
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Not enough permissions to update this task status"

def test_assign_task_as_manager(client: TestClient, manager_token: str, admin_token: str, get_member_user: User, db_session: Session):
    team_id = create_test_team(client, admin_token, "Assign Task Team")
    task_id = client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Task to be Assigned",
            "description": "",
            "team_id": team_id,
            "status": "todo"
        }
    ).json()["id"]

    response = client.patch(
        f"/api/v1/tasks/{task_id}/assign",
        headers={
            "Authorization": f"Bearer {manager_token}"
        },
        json={
            "assignee_id": get_member_user.id
        }
    )
    assert response.status_code == 200
    assert response.json()["assignee"]["id"] == get_member_user.id

def test_delete_task_as_admin(client: TestClient, admin_token: str, db_session: Session):
    team_id = create_test_team(client, admin_token, "Delete Task Team")
    task_id = client.post(
        "/api/v1/tasks/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "title": "Task to Delete",
            "description": "",
            "team_id": team_id,
            "status": "todo"
        }
    ).json()["id"]

    response = client.delete(
        f"/api/v1/tasks/{task_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 204
    
    deleted_task = db_session.query(Task).filter(Task.id == task_id).first()
    assert deleted_task is None

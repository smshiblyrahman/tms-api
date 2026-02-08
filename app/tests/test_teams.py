from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.team import Team, TeamMember

def test_create_team_as_admin(client: TestClient, admin_token: str, get_admin_user: User):
    response = client.post(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Admin Team",
            "description": "Team created by admin"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Admin Team"
    assert data["creator_id"] == get_admin_user.id

def test_create_team_as_manager(client: TestClient, manager_token: str, get_manager_user: User):
    response = client.post(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {manager_token}"
        },
        json={
            "name": "Manager Team",
            "description": "Team created by manager"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Manager Team"
    assert data["creator_id"] == get_manager_user.id

def test_create_team_as_member_forbidden(client: TestClient, member_token: str):
    response = client.post(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {member_token}"
        },
        json={
            "name": "Member Team",
            "description": "Team created by member"
        }
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Not enough permissions"

def test_read_teams(client: TestClient, admin_token: str, db_session: Session):
    # Create a team first
    client.post(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "General Team",
            "description": "General purpose team"
        }
    )
    response = client.get(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert any(team["name"] == "General Team" for team in data)

def test_read_specific_team_as_member_without_access(client: TestClient, admin_token: str, member_token: str, get_admin_user: User, get_member_user: User, db_session: Session):
    # Create a team by admin
    create_team_response = client.post(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Exclusive Team",
            "description": "Only for select members"
        }
    )
    team_id = create_team_response.json()["id"]

    # Member tries to read team they are not part of
    response = client.get(
        f"/api/v1/teams/{team_id}",
        headers={
            "Authorization": f"Bearer {member_token}"
        }
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Not enough permissions to view this team"

def test_read_specific_team_as_member_with_access(client: TestClient, admin_token: str, member_token: str, get_admin_user: User, get_member_user: User, db_session: Session):
    # Create a team by admin
    create_team_response = client.post(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Accessible Team",
            "description": "Accessible by member"
        }
    )
    team_id = create_team_response.json()["id"]

    # Add member to the team
    client.post(
        f"/api/v1/teams/{team_id}/members",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "user_id": get_member_user.id
        }
    )

    # Member tries to read team they are part of
    response = client.get(
        f"/api/v1/teams/{team_id}",
        headers={
            "Authorization": f"Bearer {member_token}"
        }
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Accessible Team"

def test_add_team_member_as_admin(client: TestClient, admin_token: str, get_admin_user: User, get_member_user: User, db_session: Session):
    create_team_response = client.post(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Dev Team",
            "description": ""
        }
    )
    team_id = create_team_response.json()["id"]

    response = client.post(
        f"/api/v1/teams/{team_id}/members",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "user_id": get_member_user.id
        }
    )
    assert response.status_code == 200
    # Verify membership in DB (via relationship, not directly in response)
    team = db_session.query(Team).filter(Team.id == team_id).first()
    assert get_member_user in team.members

def test_add_team_member_as_member_forbidden(client: TestClient, member_token: str, get_admin_user: User, get_member_user: User, db_session: Session):
    create_team_response = client.post(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {get_admin_user.id}"
        },
        json={
            "name": "Another Team",
            "description": ""
        }
    )
    team_id = create_team_response.json()["id"]

    response = client.post(
        f"/api/v1/teams/{team_id}/members",
        headers={
            "Authorization": f"Bearer {member_token}"
        },
        json={
            "user_id": get_member_user.id
        }
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Not enough permissions"

def test_remove_team_member_as_admin(client: TestClient, admin_token: str, get_admin_user: User, get_member_user: User, db_session: Session):
    create_team_response = client.post(
        "/api/v1/teams/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Remove Test Team",
            "description": ""
        }
    )
    team_id = create_team_response.json()["id"]

    client.post(
        f"/api/v1/teams/{team_id}/members",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "user_id": get_member_user.id
        }
    )

    response = client.delete(
        f"/api/v1/teams/{team_id}/members/{get_member_user.id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 204
    
    # Verify removal in DB
    team = db_session.query(Team).filter(Team.id == team_id).first()
    assert get_member_user not in team.members

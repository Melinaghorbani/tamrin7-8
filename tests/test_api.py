"""
Smart Team Task Manager - Automated Test Suite
Compliant with Chapter 5 Automated Testing Specifications.

Covering:
- Unit Tests: Pydantic Validation & Domain Rules (Auth & Tasks)
- Integration Tests: Multi-step API flows with In-Memory State (Auth & Tasks)
- System / E2E Tests: End-to-end system health, CRUD lifecycle, and cascade verification
"""
import pytest
from pydantic import ValidationError
from fastapi.testclient import TestClient
from app.main import app, UserRegisterRequest, TaskCreateRequest, validate_ai_priority_output

client = TestClient(app)


# =====================================================================
# Unit Tests (تست‌های واحد - اعتبارسنجی مدل‌ها و داده‌های ورودی)
# =====================================================================

def test_unit_user_register_validation():
    """
    TC-AUTH-01 (Unit Test):
    اعتبارسنجی فیلدهای ثبت‌نام کاربر (طول پسورد و ساختار ایمیل)
    - پسورد کمتر از ۸ کاراکتر باید خطای ValidationError تولید کند.
    - ایمیل نامعتبر باید رد شود.
    - ورودی استاندارد باید با موفقیت مدل را بسازد.
    """
    # 1. Password shorter than 8 characters must fail validation
    with pytest.raises(ValidationError):
        UserRegisterRequest(
            name="Test User",
            email="valid.email@example.com",
            password="short"
        )

    # 2. Invalid email format must fail validation
    with pytest.raises(ValidationError):
        UserRegisterRequest(
            name="Test User",
            email="invalid-email-address",
            password="StrongPassword123!"
        )

    # 3. Valid payload must succeed
    valid_user = UserRegisterRequest(
        name="Valid User",
        email="valid.user@example.com",
        password="ValidPassword2026!"
    )
    assert valid_user.name == "Valid User"
    assert valid_user.email == "valid.user@example.com"


def test_unit_task_priority_and_status_validation():
    """
    TC-TASK-02 (Unit Test):
    اعتبارسنجی اولویت و وضعیت تسک بر اساس قوانین الگو (Regex Pattern)
    - اولویت غیرمجاز (مانند SUPER_URGENT) باید با خطای ValidationError مواجه شود.
    - وضعیت غیرمجاز (مانند BLOCKED) باید رد شود.
    - مقادیر مجاز باید با موفقیت اعتبارسنجی شوند.
    """
    # 1. Invalid priority
    with pytest.raises(ValidationError):
        TaskCreateRequest(
            title="Deploy release",
            priority="SUPER_URGENT",
            status="TODO"
        )

    # 2. Invalid status
    with pytest.raises(ValidationError):
        TaskCreateRequest(
            title="Deploy release",
            priority="HIGH",
            status="BLOCKED"
        )

    # 3. Valid payload
    valid_task = TaskCreateRequest(
        title="Valid Task Definition",
        priority="HIGH",
        status="IN_PROGRESS"
    )
    assert valid_task.title == "Valid Task Definition"
    assert valid_task.priority == "HIGH"
    assert valid_task.status == "IN_PROGRESS"


# =====================================================================
# Integration Tests (تست‌های یکپارچه‌سازی ماژول‌ها و پایگاه داده در حافظه)
# =====================================================================

def test_integration_auth_flow():
    """
    TC-INT-03 (Integration Test):
    جریان یکپارچه ثبت‌نام کاربر جدید، مدیریت خطای ایمیل تکراری و ورود به سیستم
    """
    test_email = "new.engineer@example.com"
    test_password = "SecurePassword2026!"

    # 1. Register new user
    reg_response = client.post(
        "/api/users/register",
        json={
            "name": "Ali Alavi",
            "email": test_email,
            "password": test_password,
        },
    )
    assert reg_response.status_code == 201
    reg_data = reg_response.json()
    assert reg_data["success"] is True
    assert reg_data["data"]["email"] == test_email
    assert reg_data["data"]["role"] == "MEMBER"

    # 2. Duplicate registration should return 409 Conflict
    dup_response = client.post(
        "/api/users/register",
        json={
            "name": "Duplicate User",
            "email": test_email,
            "password": test_password,
        },
    )
    assert dup_response.status_code == 409
    assert "already exists" in dup_response.json()["detail"]

    # 3. Login with registered user credentials
    login_response = client.post(
        "/api/users/login",
        json={
            "email": test_email,
            "password": test_password,
        },
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert login_data["success"] is True
    assert "accessToken" in login_data["data"]
    assert login_data["data"]["tokenType"] == "Bearer"
    assert login_data["data"]["user"]["email"] == test_email


def test_integration_task_crud_and_filtering():
    """
    TC-INT-04 (Integration Test):
    ایجاد، ویرایش، و فیلتر کردن تسک در لایه سرویس و ذخیره‌سازی داده
    """
    # 1. Create task
    create_res = client.post(
        "/api/tasks",
        json={
            "title": "Set up CI/CD Pipeline Automation",
            "description": "Configure GitHub Actions and Docker build check",
            "priority": "HIGH",
            "status": "TODO",
        },
    )
    assert create_res.status_code == 201
    created_task = create_res.json()["data"]
    task_id = created_task["id"]
    assert created_task["title"] == "Set up CI/CD Pipeline Automation"

    # 2. Update task status to IN_PROGRESS
    update_res = client.put(
        f"/api/tasks/{task_id}",
        json={
            "status": "IN_PROGRESS",
            "priority": "URGENT",
        },
    )
    assert update_res.status_code == 200
    updated_task = update_res.json()["data"]
    assert updated_task["status"] == "IN_PROGRESS"
    assert updated_task["priority"] == "URGENT"

    # 3. Query tasks with status filter
    filter_res = client.get("/api/tasks?status=IN_PROGRESS")
    assert filter_res.status_code == 200
    items = filter_res.json()["data"]["items"]
    assert any(t["id"] == task_id for t in items)


# =====================================================================
# System / E2E Tests (تست سیستم و جریان جامع کسب‌وکار)
# =====================================================================

def test_system_full_business_workflow():
    """
    TC-SYS-05 (System E2E Test):
    آزمون جامع چرخه کامل سیستم:
    بررسی سلامت سرور -> استعلام هویت کاربر -> ایجاد تسک -> خواندن تسک -> حذف و پاکسازی -> تأیید عدم وجود
    """
    # Step 1: System Health Check
    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "UP"

    # Step 2: Retrieve Current User Profile
    me_res = client.get("/api/users/me")
    assert me_res.status_code == 200
    assert me_res.json()["data"]["role"] in ["MEMBER", "ADMIN", "TEAM_LEAD"]

    # Step 3: Create a Dedicated System Test Task
    task_res = client.post(
        "/api/tasks",
        json={
            "title": "System E2E Verification Task",
            "description": "Verifying end-to-end task deletion workflow",
            "priority": "MEDIUM",
            "status": "TODO",
        },
    )
    assert task_res.status_code == 201
    task_id = task_res.json()["data"]["id"]

    # Step 4: Verify task exists via GET
    get_res = client.get(f"/api/tasks/{task_id}")
    assert get_res.status_code == 200
    assert get_res.json()["data"]["id"] == task_id

    # Step 5: Delete Task (204 No Content)
    del_res = client.delete(f"/api/tasks/{task_id}")
    assert del_res.status_code == 204

    # Step 6: Verify Task is gone (404 Not Found)
    verify_res = client.get(f"/api/tasks/{task_id}")
    assert verify_res.status_code == 404


# =====================================================================
# AI Feature Tests (Chapter 8 - Smart Priority Suggestion & Validation)
# =====================================================================

def test_unit_ai_priority_output_validation():
    """
    TC-AI-01 (Unit Test):
    اعتبارسنجی خروجی مدل هوش مصنوعی در برابر لیست مجاز (Allowlist) و بازه اطمینان
    """
    # Valid priority gets normalized and accepted
    priority, conf, valid = validate_ai_priority_output("high", 0.91)
    assert priority == "HIGH"
    assert conf == 0.91
    assert valid is True

    # Invalid / hallucinated priority falls back safely to MEDIUM
    fallback_priority, fallback_conf, fallback_valid = validate_ai_priority_output("SUPER_CRITICAL", 1.5)
    assert fallback_priority == "MEDIUM"
    assert fallback_conf == 0.5
    assert fallback_valid is False


def test_integration_ai_suggest_priority():
    """
    TC-AI-02 (Integration Test):
    بررسی عملکرد Endpoint پیشنهاد اولویت هوشمند و نیاز به تایید انسانی (Human-in-the-Loop)
    """
    res = client.post(
        "/api/ai/suggest-priority",
        json={
            "title": "Fix login security issue",
            "description": "Patch JWT signature validation bypass vulnerability",
        },
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["priority"] == "URGENT"
    assert 0.0 <= data["confidence"] <= 1.0
    assert data["validationPassed"] is True
    assert data["requiresHumanReview"] is True

    # Invalid short title must be rejected with 422 Unprocessable Entity
    bad_res = client.post("/api/ai/suggest-priority", json={"title": "ab"})
    assert bad_res.status_code == 422

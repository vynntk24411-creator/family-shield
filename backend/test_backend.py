
import httpx
import getpass
import sys
from uuid import uuid4

BASE_URL = "http://127.0.0.1:8080/api"

results = []
client = httpx.Client(timeout=30)


def check(name, method, path, expected, token=None, **kwargs):
    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = client.request(
        method,
        BASE_URL + path,
        headers=headers,
        **kwargs
    )

    passed = response.status_code == expected

    results.append(passed)

    print(
        f"[{'PASS' if passed else 'FAIL'}] "
        f"{name} | HTTP {response.status_code}"
    )

    if not passed:
        print(f"       Expected: {expected}")
        raise RuntimeError(name)

    if response.content:
        return response.json()

    return None


def run_tests():
    owner_password = getpass.getpass(
        "Nhap mat khau Ba Hoa: "
    )

    helper_password = getpass.getpass(
        "Nhap mat khau Chi Lan: "
    )

    print("\n===== AUTHENTICATION =====")

    check(
        "Health check",
        "GET", "/health", 200
    )

    owner = check(
        "Owner login",
        "POST", "/auth/login", 200,
        json={
            "email": "owner@example.com",
            "password": owner_password
        }
    )

    helper = check(
        "Helper login",
        "POST", "/auth/login", 200,
        json={
            "email": "helper@example.com",
            "password": helper_password
        }
    )

    owner_token = owner["access_token"]
    helper_token = helper["access_token"]
    helper_id = helper["user"]["user_id"]

    check(
        "Owner JWT",
        "GET", "/auth/me", 200,
        token=owner_token
    )

    check(
        "Helper JWT",
        "GET", "/auth/me", 200,
        token=helper_token
    )

    check(
        "Missing token rejected",
        "GET", "/auth/me", 401
    )

    check(
        "Invalid token rejected",
        "GET", "/auth/me", 401,
        token="invalid-test-token"
    )

    print("\n===== CASE MANAGEMENT =====")

    case = check(
        "Create case",
        "POST", "/cases", 201,
        token=owner_token,
        json={
            "mode": "incident",
            "title": f"AUTO TEST - {uuid4().hex[:8]}"
        }
    )

    case_id = case["case_id"]
    case_path = f"/cases/{case_id}"

    check(
        "List cases",
        "GET", "/cases", 200,
        token=owner_token
    )

    check(
        "View case",
        "GET", case_path, 200,
        token=owner_token
    )

    updated = check(
        "Update case",
        "PATCH", case_path, 200,
        token=owner_token,
        json={"amount_vnd": 20000000}
    )

    assert updated["amount_vnd"] == 20000000

    saved = check(
        "Reload saved case",
        "GET", case_path, 200,
        token=owner_token
    )

    assert saved["amount_vnd"] == 20000000

    check(
        "Unauthorized helper access",
        "GET", case_path, 403,
        token=helper_token
    )

    print("\n===== FAMILY SHARING =====")

    invite = check(
        "Create invitation",
        "POST", case_path + "/invites", 201,
        token=owner_token,
        json={
            "helper_user_id": helper_id,
            "helper_name": "Chi Lan",
            "relation": "Con gai",
            "scope": "summary",
            "allow_pdf": False
        }
    )

    invite_id = invite["invite_id"]
    invite_token = invite["token"]
    invite_code = invite["code"]

    shared_path = f"/shared/cases/{case_id}"

    check(
        "Access before acceptance",
        "GET", shared_path, 403,
        token=helper_token
    )

    wrong_code = (
        "00000000"
        if invite_code != "00000000"
        else "11111111"
    )

    check(
        "Reject wrong invitation code",
        "POST",
        f"/invites/{invite_token}/accept",
        403,
        token=helper_token,
        json={"code": wrong_code}
    )

    check(
        "Accept invitation",
        "POST",
        f"/invites/{invite_token}/accept",
        200,
        token=helper_token,
        json={"code": invite_code}
    )

    shared = check(
        "View shared case",
        "GET", shared_path, 200,
        token=helper_token
    )

    print("\n===== PRIVACY & AUTHORIZATION =====")

    privacy_pass = (
        shared["scope"] == "summary"
        and "amount_vnd" not in shared
        and "title" not in shared
        and "owner_id" not in shared
    )

    results.append(privacy_pass)

    print(
        "[PASS] Summary privacy"
        if privacy_pass
        else "[FAIL] Summary privacy"
    )

    if not privacy_pass:
        raise RuntimeError("Summary privacy")

    check(
        "Helper cannot edit case",
        "PATCH", case_path, 403,
        token=helper_token,
        json={"amount_vnd": 1}
    )

    check(
        "Helper cannot close case",
        "POST", case_path + "/close", 403,
        token=helper_token
    )

    check(
        "Revoke invitation",
        "DELETE",
        case_path + f"/invites/{invite_id}",
        204,
        token=owner_token
    )

    check(
        "Access denied after revoke",
        "GET", shared_path, 403,
        token=helper_token
    )

    print("\n===== CASE LIFECYCLE =====")

    closed = check(
        "Close case",
        "POST", case_path + "/close", 200,
        token=owner_token
    )

    assert closed["status"] == "closed"

    check(
        "Reject editing closed case",
        "PATCH", case_path, 409,
        token=owner_token,
        json={"title": "Should be rejected"}
    )


if __name__ == "__main__":
    failed = False

    try:
        run_tests()

    except Exception as error:
        failed = True

        print("\nTEST STOPPED")
        print("Error type:", type(error).__name__)

    finally:
        client.close()

        passed = sum(results)
        total = len(results)

        print("\n==============================")
        print("FAMILY SHIELD TEST REPORT")
        print("==============================")
        print(f"Executed: {total}")
        print(f"Passed:   {passed}")
        print(f"Failed:   {total - passed}")

        if not failed and total == 25 and passed == total:
            print("RESULT: ALL TESTS PASSED")
        else:
            print("RESULT: NEEDS FIX")

    sys.exit(1 if failed else 0)

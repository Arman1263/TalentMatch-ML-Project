import json
import mimetypes
import urllib.error
import urllib.request
from pathlib import Path
from uuid import uuid4


BASE = "http://127.0.0.1:8000"


def request(method, path, body=None, token=None, form_file=None):
    headers = {}
    data = None
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if form_file:
        boundary = "----TalentMatchE2E"
        file_path = Path(form_file)
        file_bytes = file_path.read_bytes()
        content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        chunks = [
            f"--{boundary}\r\n".encode(),
            f'Content-Disposition: form-data; name="file"; filename="{file_path.name}"\r\n'.encode(),
            f"Content-Type: {content_type}\r\n\r\n".encode(),
            file_bytes,
            f"\r\n--{boundary}--\r\n".encode(),
        ]
        data = b"".join(chunks)
        headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as response:
            payload = response.read()
            return response.status, json.loads(payload) if payload else None
    except urllib.error.HTTPError as error:
        payload = error.read()
        return error.code, json.loads(payload) if payload else None


def register(email, role, name):
    status, body = request("POST", "/auth/register", {
        "email": email,
        "password": "StrongPass123",
        "role": role,
        "full_name": name,
    })
    assert status == 201, (status, body)
    status, body = request("POST", "/auth/login", {"email": email, "password": "StrongPass123"})
    assert status == 200, (status, body)
    return body["access_token"]


suffix = uuid4().hex[:8]
candidate_email = f"container_candidate_{suffix}@example.com"
recruiter_email = f"container_recruiter_{suffix}@example.com"

candidate_token = register(candidate_email, "candidate", "Container E2E Candidate")
recruiter_token = register(recruiter_email, "recruiter", "Container E2E Recruiter")

status, profile = request("PATCH", "/candidates/me", {
    "phone": "5551234567",
    "location": "Pune",
    "headline": "Python Backend Developer",
    "skills": ["Python", "FastAPI", "PostgreSQL", "SQL"],
}, token=candidate_token)
assert status == 200, (status, profile)

pdf_files = list(Path("/app/storage/resumes").glob("*.pdf"))
pdf_file = next((path for path in pdf_files if path.name == "z_e2e.pdf"), pdf_files[0] if pdf_files else None)
assert pdf_file, "No PDF fixture available"
status, upload = request("POST", "/resumes/upload", token=candidate_token, form_file=pdf_file)
assert status == 200, (status, upload)

status, job = request("POST", "/jobs/", {
    "title": f"E2E Python Engineer {suffix}",
    "description": "Build Python APIs with FastAPI, PostgreSQL and Docker for a production platform.",
    "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
    "location": "Pune",
    "employment_type": "Full-time",
    "experience_required": 2,
}, token=recruiter_token)
assert status == 201, (status, job)

browse_status, browse = request("GET", "/jobs/?search=E2E")
assert browse_status == 200
assert any(item["id"] == job["id"] for item in browse)

status, application = request("POST", "/applications/", {
    "job_id": job["id"],
    "resume_id": upload["resume_id"],
}, token=candidate_token)
assert status == 201, (status, application)

duplicate_status, duplicate = request("POST", "/applications/", {"job_id": job["id"]}, token=candidate_token)
assert duplicate_status == 409, (duplicate_status, duplicate)

status, match = request("POST", f"/matching/{job['id']}", token=candidate_token)
assert status == 200, (status, match)
assert 0 <= match["matching_score"] <= 100
assert isinstance(match["matched_skills"], list)
assert isinstance(match["missing_skills"], list)

status, my_applications = request("GET", "/applications/my-applications", token=candidate_token)
assert status == 200
assert any(item["id"] == application["id"] for item in my_applications)

status, received = request("GET", "/applications/received", token=recruiter_token)
assert status == 200
assert any(item["id"] == application["id"] for item in received)
submitted_application = next(item for item in received if item["id"] == application["id"])
assert submitted_application["resume_id"] == upload["resume_id"]
assert submitted_application["resume_file_name"]

download_req = urllib.request.Request(
    BASE + f"/applications/{application['id']}/resume",
    headers={"Authorization": f"Bearer {recruiter_token}"},
)
with urllib.request.urlopen(download_req) as download_response:
    resume_bytes = download_response.read()
assert resume_bytes, "Recruiter resume download returned an empty file"

status, ranked = request("GET", f"/matching/job/{job['id']}/candidates", token=recruiter_token)
assert status == 200, (status, ranked)
assert ranked

status, updated = request("PATCH", f"/applications/{application['id']}/status", {"status": "shortlisted"}, token=recruiter_token)
assert status == 200, (status, updated)
assert updated["status"] == "shortlisted"

status, candidate_apps = request("GET", "/applications/my-applications", token=candidate_token)
assert status == 200
assert candidate_apps[0]["status"] == "shortlisted"

print(json.dumps({
    "candidate_email": candidate_email,
    "recruiter_email": recruiter_email,
    "profile": profile,
    "upload": upload,
    "job_id": job["id"],
    "application_id": application["id"],
    "match": match,
    "received_count": len(received),
    "ranked_count": len(ranked),
    "updated_status": updated["status"],
    "submitted_resume_id": submitted_application["resume_id"],
    "resume_download_bytes": len(resume_bytes),
}, indent=2))

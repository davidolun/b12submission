import os
import json
import hmac
import hashlib
import datetime
import requests

def submit_application():
    # Configuration
    secret = os.getenv("SIGNING_SECRET", "hello-there-from-b12")
    url = "https://b12.io/apply/submission"
    
    # Collect data from environment variables
    # These should be set in the GitHub Action or CI environment
    name = os.getenv("NAME", "Your Name")
    email = os.getenv("EMAIL", "you@example.com")
    resume_link = os.getenv("RESUME_LINK", "https://example.com/resume.pdf")
    repository_link = os.getenv("REPOSITORY_LINK", "https://github.com/your/repo")
    action_run_link = os.getenv("ACTION_RUN_LINK", "https://github.com/your/repo/actions/runs/123")
    
    # Generate timestamp in ISO 8601 format
    timestamp = datetime.datetime.utcnow().isoformat(timespec='milliseconds') + 'Z'
    
    # Create payload
    payload = {
        "action_run_link": action_run_link,
        "email": email,
        "name": name,
        "repository_link": repository_link,
        "resume_link": resume_link,
        "timestamp": timestamp
    }
    
    # Canonicalize JSON: compact separators, sorted keys, UTF-8 encoded
    json_payload = json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
    raw_payload = json_payload.encode('utf-8')
    
    # Generate HMAC-SHA256 signature
    signature = hmac.new(
        secret.encode('utf-8'),
        raw_payload,
        hashlib.sha256
    ).hexdigest()
    
    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": f"sha256={signature}"
    }
    
    # Post to B12
    print(f"Submitting payload: {json_payload}")
    response = requests.post(url, data=raw_payload, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        if data.get("success"):
            print("Submission successful!")
            print(f"Receipt: {data.get('receipt')}")
        else:
            print(f"Submission failed: {data}")
    else:
        print(f"HTTP Error {response.status_code}: {response.text}")

if __name__ == "__main__":
    submit_application()

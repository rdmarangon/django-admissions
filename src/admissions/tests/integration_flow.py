import requests
import sys

BASE_URL = "http://127.0.0.1:8000/api"


def run_integration_test():
    session = requests.Session()
    print("🚀 Starting Complete Recruitment (Admin + Candidate)...")

    try:
        # --- [ADMIN] STEP 0: Selection Process ---
        print("\n[Step 0] Admin: Ensuring Selection Process exists...")
        process_payload = {
            "title": "Global Tech Talent 2026",
            "status": "OPEN",
            "starts_at": "2026-01-01T00:00:00Z",
        }
        res = session.post(
            f"{BASE_URL}/management/selection-processes/", json=process_payload
        )

        if res.status_code == 201:
            process_id = res.json()["id"]
            print(f"✅ Created new process ID: {process_id}")
        else:
            res = session.get(f"{BASE_URL}/management/selection-processes/")
            res.raise_for_status()
            process_id = res.json()[0]["id"]
            print(f"✅ Using existing process ID: {process_id}")

        # --- [ADMIN] STEP 1: Vacancy ---
        print("\n[Step 1] Admin: Creating a new Vacancy...")
        vacancy_data = {
            "title": "Staff Engineer - FreeBSD & Python",
            "slots": 3,
            "status": "OPEN",
            "selection_process_id": process_id,
        }
        res = session.post(f"{BASE_URL}/management/vacancies/", json=vacancy_data)
        res.raise_for_status()
        vacancy_id = res.json()["id"]
        print(f"✅ Vacancy created (ID: {vacancy_id})")

        # --- [ADMIN] STEP 1.5: Criteria ---
        print("\n[Step 1.5] Admin: Adding scoring criteria...")
        criteria = [
            {"label": "Kernel/System Experience", "max_points": 50, "display_order": 1},
            {
                "label": "Django Architecture Mastery",
                "max_points": 50,
                "display_order": 2,
            },
        ]
        for item in criteria:
            res = session.post(
                f"{BASE_URL}/management/vacancies/{vacancy_id}/criteria/", json=item
            )
            res.raise_for_status()
        print("✅ Criteria setup complete.")

        # --- [CANDIDATE] STEP 2: Start ---
        print(f"\n[Step 2] Candidate: Initializing session for Vacancy {vacancy_id}...")
        res = session.post(f"{BASE_URL}/apply/start/{vacancy_id}/")
        res.raise_for_status()
        print(f"✅ Session state: {res.json().get('message')}")

        # --- [CANDIDATE] STEP 3: Identify ---
        print("\n[Step 3] Candidate: Identifying...")
        person_data = {
            "full_name": "Rodrigo Damasceno Marangon",
            "email": "r.marangon@gmail.com",
        }
        res = session.post(f"{BASE_URL}/apply/identify/", json=person_data)
        res.raise_for_status()
        print(f"✅ Candidate linked: {res.json()['full_name']}")

        # --- [CANDIDATE] STEP 4: Evidences ---
        print("\n[Step 4] Candidate: Fetching criteria and submitting evidence...")
        # Get what we need to answer
        res = session.get(f"{BASE_URL}/apply/criteria/")
        res.raise_for_status()
        criteria_list = res.json()

        for crit in criteria_list:
            evidence_payload = {
                "criterion_id": crit["id"],
                "payload": f"Proven experience in {crit['label']} on FreeBSD 14.0 systems.",
            }
            res = session.post(f"{BASE_URL}/apply/evidence/", json=evidence_payload)
            res.raise_for_status()
            print(f"✅ Evidence sent for: {crit['label']}")

        # --- [CANDIDATE] STEP 5: Finalize ---
        print("\n[Step 5] Candidate: Submitting final application...")
        res = session.post(f"{BASE_URL}/apply/submit/")
        res.raise_for_status()

        result = res.json()
        print(f"\n🎉 SAGA COMPLETE!")
        print(f"📌 Application ID: {result['application_id']}")
        print(f"📌 Candidate: {result['candidate']}")
        print(f"📌 Vacancy: {result['vacancy']}")

        # --- [NEGATIVE TEST] STEP 5.5: Double submission check ---
        print("\n[Step 5.5] Testing Idempotency: Trying to apply again...")
        res_retry = session.post(f"{BASE_URL}/apply/submit/")

        if res_retry.status_code in [400, 403]: 
            print("✅ Success: System correctly blocked retry (session cleared or double submission)!")
        else:
            print(
                f"❌ Failure: System allowed double submission (Status: {res_retry.status_code})"
            )

    except requests.exceptions.HTTPError as e:
        print(f"\n❌ Integration Failed!")
        print(f"Status Code: {e.response.status_code}")
        print(f"Server Response: {e.response.text}")
    except Exception as e:
        print(f"\n❌ Unexpected Error: {str(e)}")

        # --- [ADMIN] STEP 6: Evaluation ---
        print("\n[Step 6] Admin: Evaluating submitted evidences...")
        # First, we need to know what evidences were generated for this application
        # (In a real system, an admin would list all evidences for an application)
        from admissions.models import ApplicationCriterionEvidence

        evidences = ApplicationCriterionEvidence.objects.filter(
            person_vacancy_application_id=result["application_id"]
        )

        for ev in evidences:
            eval_payload = {
                "approved": True,
                "points_awarded": 45.0,
                "justification": "Excellent",
                "evaluated_by": "Senior Architect",
            }
            res = session.post(
                f"{BASE_URL}/management/evidence/{ev.id}/evaluate/", json=eval_payload
            )
            res.raise_for_status()
            print(
                f"✅ Evidence ID {ev.id} evaluated with {eval_payload['points_awarded']} points."
            )

        # --- [ADMIN] STEP 7: Final Ranking (Snapshot) ---
        print("\n[Step 7] Admin: Generating final ranking snapshot...")
        res = session.post(f"{BASE_URL}/management/vacancies/{vacancy_id}/snapshot/")
        res.raise_for_status()

        snapshot = res.json()
        print(f"✅ Snapshot Generated! Checksum: {snapshot['checksum'][:16]}...")

        print("\n📊 FINAL RANKING:")
        for rank in snapshot["result_json"]["ranking"]:
            print(f"🥇 {rank['candidate_name']} - Score: {rank['total_score']}")

        print("\n🏆 COMPLETE: From Vacancy Creation to Final Ranking.")


if __name__ == "__main__":
    run_integration_test()

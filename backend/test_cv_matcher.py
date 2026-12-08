import os
import sys
import pymysql

# Set paths
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from database.db_connection import (
    init_db,
    insert_candidate,
    update_candidate_match,
    get_candidate,
    get_all_candidates
)
from backend.cv_parser import extract_cv_data
from backend.linkedin_service import scrape_linkedin_profile
from backend.matcher import cross_check_cv_and_linkedin

def run_system_verification():
    print("Running CV & LinkedIn verification tests...")

    # 1. Database initialization
    init_db()
    print("[1/4] Database connection OK")

    sample_resume = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Pritam_Gangurde_Resume.pdf")
    if not os.path.exists(sample_resume):
        sample_resume = "Pritam_Gangurde_Resume.pdf"
    
    cv_data = extract_cv_data(sample_resume)
    print(f"[2/4] Parsed CV: {cv_data['name']} ({cv_data['linkedin_url']})")

    # 2. Match test case
    cand_id_a = insert_candidate(
        name=cv_data["name"],
        email=cv_data["email"],
        phone=cv_data["phone"],
        linkedin_url=cv_data["linkedin_url"],
        educational_background=cv_data["educational_background"],
        professional_background=cv_data["professional_background"],
        experiences=cv_data["experiences"],
        skills=cv_data["skills"],
        raw_cv_text=cv_data.get("raw_cv_text", "")
    )
    li_data_a = scrape_linkedin_profile(cv_data["linkedin_url"], candidate_hint_name=cv_data["name"])
    status_a, score_a, reason_a = cross_check_cv_and_linkedin(cv_data, li_data_a)
    update_candidate_match(cand_id_a, status_a, score_a, reason_a, li_data_a)
    record_a = get_candidate(cand_id_a)
    assert record_a['match_status'] == "Matched with LinkedIn profile", f"Expected Matched but got {record_a['match_status']}"
    print(f"[3/4] PASS match case (ID #{cand_id_a}, score={score_a})")

    # 3. Mismatch test case
    mismatch_cv = cv_data.copy()
    mismatch_cv["name"] = "Pritam Gangurde"
    mismatch_cv["linkedin_url"] = "https://www.linkedin.com/in/john-doe-mismatch"

    cand_id_b = insert_candidate(
        name=mismatch_cv["name"],
        email="pritam.test@example.com",
        phone="+91 9876543210",
        linkedin_url=mismatch_cv["linkedin_url"],
        educational_background="B.Tech Computer Science",
        professional_background="Full Stack Developer",
        experiences="Software development projects",
        skills="Python, SQL, React",
        raw_cv_text="Resume with mismatched LinkedIn profile"
    )
    li_data_b = scrape_linkedin_profile(mismatch_cv["linkedin_url"], candidate_hint_name=mismatch_cv["name"])
    status_b, score_b, reason_b = cross_check_cv_and_linkedin(mismatch_cv, li_data_b)
    update_candidate_match(cand_id_b, status_b, score_b, reason_b, li_data_b)
    record_b = get_candidate(cand_id_b)
    assert record_b['match_status'] == "LinkedIn profile doesn't match", f"Expected Mismatch but got {record_b['match_status']}"
    print(f"[4/4] PASS mismatch case (ID #{cand_id_b}, score={score_b})")

    all_cands = get_all_candidates()
    print(f"Total records in DB: {len(all_cands)}")
    print("All verification tests passed.")

if __name__ == "__main__":
    run_system_verification()

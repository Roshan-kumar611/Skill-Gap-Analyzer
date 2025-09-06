from flask import Flask, render_template, request
import re

app = Flask(__name__)

# Sample job role skill requirements
JOB_ROLES = {
    "Data Analyst": ["Python", "SQL", "Tableau", "Statistics"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "React", "Node.js"],
    "AI Engineer": ["Python", "Machine Learning", "Deep Learning", "NLP"],
    "Cybersecurity Analyst": ["Networking", "Linux", "Firewalls", "Cryptography"],
}

def normalize_skill(s: str) -> str:
    """
    Normalize a skill string for comparison:
    - lowercase
    - remove characters except a-z, 0-9, + and #
    This turns "Node.js" -> "nodejs", "SQL" -> "sql", "C++" -> "c++"
    """
    if not s:
        return ""
    s = s.strip().lower()
    # keep letters, digits, plus and hash; remove other punctuation & spaces
    s = re.sub(r'[^a-z0-9+#]+', '', s)
    return s

@app.route("/", methods=["GET", "POST"])
def index():
    gap_results = None
    if request.method == "POST":
        raw = request.form.get("skills", "")
        # split on commas, semicolons, or newlines and remove empties
        user_skill_list = [sk.strip() for sk in re.split(r'[,\n;]+', raw) if sk.strip()]

        # normalized set of user skills
        user_norm_set = set(normalize_skill(sk) for sk in user_skill_list if sk)

        job_role = request.form.get("job_role", "")
        required_skills = JOB_ROLES.get(job_role, [])

        # create mapping: normalized -> original required name
        req_norm_map = {normalize_skill(sk): sk for sk in required_skills}
        req_norm_set = set(req_norm_map.keys())

        # compute matched and missing using normalized values
        matched_norms = req_norm_set & user_norm_set
        missing_norms = req_norm_set - user_norm_set

        matched_skills = [req_norm_map[n] for n in matched_norms]
        missing_skills = [req_norm_map[n] for n in missing_norms]

        gap_results = {
            "job_role": job_role,
            "user_skills": user_skill_list,
            "required_skills": required_skills,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
        }

    return render_template("index.html", job_roles=JOB_ROLES.keys(), results=gap_results)

if __name__ == "__main__":
    app.run(debug=True)

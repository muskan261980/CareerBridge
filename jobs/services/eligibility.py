
def evaluate_eligibility(student_profile, job):
    criteria = getattr(job, "eligibility", None)

    checks = []
    failures = []
    incomplete = []

    def check_academic(label, student_value, required_value):
        if required_value is None:
            return

        if student_value is None:
            incomplete.append(label)
            checks.append({
                "name": label,
                "status": "INCOMPLETE",
                "student_value": None,
                "required_value": required_value,
            })
            return

        passed = student_value >= required_value

        checks.append({
            "name": label,
            "status": "PASSED" if passed else "FAILED",
            "student_value": student_value,
            "required_value": required_value,
        })

        if not passed:
            failures.append(label)

    if criteria:
        check_academic(
            "CGPA",
            student_profile.cgpa,
            criteria.min_cgpa,
        )

        check_academic(
            "10th Percentage",
            student_profile.tenth_percentage,
            criteria.min_tenth_percentage,
        )

        check_academic(
            "12th Percentage",
            student_profile.twelfth_percentage,
            criteria.min_twelfth_percentage,
        )

    eligible_branches = list(job.eligible_branches.all())

    if eligible_branches:
        if not student_profile.branch:
            incomplete.append("Branch")
            checks.append({
                "name": "Branch",
                "status": "INCOMPLETE",
                "student_value": None,
                "required_value": [
                    item.get_branch_display()
                    for item in eligible_branches
                ],
            })
        else:
            allowed_branches = {
                item.branch for item in eligible_branches
            }

            passed = student_profile.branch in allowed_branches

            checks.append({
                "name": "Branch",
                "status": "PASSED" if passed else "FAILED",
                "student_value": student_profile.get_branch_display(),
                "required_value": [
                    item.get_branch_display()
                    for item in eligible_branches
                ],
            })

            if not passed:
                failures.append("Branch")

    student_skill_ids = set(
        student_profile.student_skills.values_list(
            "skill_id",
            flat=True,
        )
    )

    required_skills = list(
        job.required_skills.select_related("skill").all()
    )

    has_student_skills = bool(student_skill_ids)

    missing_mandatory_skills = []
    missing_optional_skills = []

    if required_skills and not has_student_skills:
        incomplete.append("Skills")

    for requirement in required_skills:
        skill_name = requirement.skill.name
        has_skill = requirement.skill_id in student_skill_ids

        if has_skill:
            checks.append({
                "name": skill_name,
                "status": "PASSED",
                "type": "MANDATORY" if requirement.is_mandatory else "OPTIONAL",
            })

        elif requirement.is_mandatory:
            missing_mandatory_skills.append(skill_name)

            checks.append({
                "name": skill_name,
                "status": "INCOMPLETE" if not has_student_skills else "FAILED",
                "type": "MANDATORY",
            })

        else:
            missing_optional_skills.append(skill_name)

            checks.append({
                "name": skill_name,
                "status": "MISSING",
                "type": "OPTIONAL",
            })

    has_skill_failure = (
        has_student_skills and bool(missing_mandatory_skills)
    )

    if failures or has_skill_failure:
        status = "NOT_ELIGIBLE"
    elif incomplete:
        status = "INCOMPLETE_PROFILE"
    else:
        status = "ELIGIBLE"

    return {
        "status": status,
        "is_eligible": status == "ELIGIBLE",
        "checks": checks,
        "failures": failures,
        "incomplete_fields": incomplete,
        "missing_mandatory_skills": missing_mandatory_skills,
        "missing_optional_skills": missing_optional_skills,
    }

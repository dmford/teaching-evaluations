import re
from pathlib import Path

import pdfplumber


def extract_text(path):
    with pdfplumber.open(path) as pdf:
        return "\n".join(
            page.extract_text() or ""
            for page in pdf.pages
        )


def extract_metadata(text, path):
    lines = text.splitlines()

    if "Faculty Instruction Evaluation" in text:
        instrument = "faculty"
        role = "instructor"
        scale_max = 5
        term = lines[1].strip()

    elif "Laboratory Courses" in text:
        instrument = "laboratory"
        role = "TA"
        scale_max = 7
        term = re.search(
            r"Laboratory Courses\s*-\s*(.+)", text
        ).group(1)

    elif "Discussion Courses" in text:
        instrument = "discussion"
        role = "TA"
        scale_max = 7
        term = re.search(
            r"Discussion Courses\s*-\s*(.+)", text
        ).group(1)

    else:
        raise ValueError("Unrecognized evaluation instrument")

    course = re.search(
        r"^Course:\s+(\w+)\s+(\w+)\s+Section:\s+(\w+)\s*-\s*(.+)",
        text,
        re.MULTILINE,
    )

    subject, course_number, section, title = course.groups()

    title = re.split(r"\s+Enrollment:", title)[0].strip()

    # Recover course titles that wrap onto a second line.
    next_line = text[course.end():].splitlines()

    if len(next_line) > 1:
        continuation = next_line[1].strip()

        if not continuation.startswith(
            ("Instructor:", "Cross Course:", "Home Dept.:",
             "Enrollment:", "Respondents:", "Response Rate:")
        ):
            continuation = re.split(
                r"\s+Respondents:", continuation
            )[0].strip()

            title += " " + continuation

    enrollment = int(
        re.search(r"Enrollment:\s*(\d+)", text).group(1)
    )

    respondents = int(
        re.search(r"Respondents:\s*(\d+)", text).group(1)
    )

    response_rate = int(
        re.search(r"Response Rate:\s*(\d+)%", text).group(1)
    )

    section_id = f"UCR_{term}_{subject}_{course_number}_{section}"

    return {
        "section_id": section_id,
        "institution": "UCR",
        "term": term,
        "subject": subject,
        "course_number": course_number,
        "section": section,
        "course_title": title,
        "instrument": instrument,
        "role": role,
        "scale_min": 1,
        "scale_max": scale_max,
        "enrollment": enrollment,
        "respondents": respondents,
        "response_rate_pct": response_rate,
        "source_file": path.name,
        "source_folder": path.parent.name,
    }


def parse_stats(path):
    text = extract_text(path)
    metadata = extract_metadata(text, path)

    scale_max = metadata["scale_max"]
    faculty = metadata["instrument"] == "faculty"

    # Rating frequencies plus N/A.
    count_columns = scale_max + 1

    # Faculty: mean, median, SD.
    # TA: mean, SD, and six benchmark statistics.
    stat_columns = 3 if faculty else 8

    total_columns = count_columns + stat_columns

    rows = []
    current = None

    for line in text.splitlines():
        line = line.strip()

        if line.startswith("* The number of N/A"):
            break

        tokens = line.split()

        if len(tokens) >= total_columns + 1:
            values = tokens[-total_columns:]
            prefix = " ".join(tokens[:-total_columns])

            numeric = all(
                re.fullmatch(r"-|\d+(?:\.\d+)?", value)
                for value in values
            )

            question = re.match(
                r"^(\d+)\s*(.+)$", prefix
            )

            if numeric and question:
                counts = [
                    0 if value == "-" else int(value)
                    for value in values[:count_columns]
                ]

                stats = [
                    None if value == "-" else float(value)
                    for value in values[count_columns:]
                ]

                current = {
                    **metadata,
                    "question_number": int(question.group(1)),
                    "question": question.group(2),
                }

                for rating, count in zip(
                    range(scale_max, 0, -1), counts[:-1]
                ):
                    current[f"rating_{rating}"] = count

                current["n_a"] = counts[-1]
                current["valid_responses"] = sum(counts[:-1])

                current["course_mean"] = stats[0]

                if faculty:
                    current.update({
                        "course_median": stats[1],
                        "course_sd": stats[2],
                    })
                else:
                    current.update({
                        "course_sd": stats[1],
                        "department_percentile": stats[2],
                        "department_mean": stats[3],
                        "department_sd": stats[4],
                        "campus_percentile": stats[5],
                        "campus_mean": stats[6],
                        "campus_sd": stats[7],
                    })

                n = current["valid_responses"]

                current["calculated_mean"] = (
                    sum(
                        rating * current[f"rating_{rating}"]
                        for rating in range(1, scale_max + 1)
                    ) / n
                    if n else None
                )

                rows.append(current)
                continue

        # Append wrapped question text.
        if current is not None and line:
            current["question"] += " " + line

    expected = {
        "discussion": 17,
        "laboratory": 19,
        "faculty": 18,
    }[metadata["instrument"]]

    if [row["question_number"] for row in rows] != list(
        range(1, expected + 1)
    ):
        raise ValueError(
            f"Unexpected question sequence: "
            f"expected {expected}, extracted {len(rows)}"
        )

    return metadata, rows


def parse_comments(path):
    if "No Comments from the students" in extract_text(path):
        return []

    comments = []
    current = []
    prompt_finished = False

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            previous_top = None

            for line in page.extract_text_lines():
                text = line["text"].strip()
                top = line["top"]

                if not text:
                    continue

                if not prompt_finished:
                    if (
                        "2000 CHARACTERS" in text.upper()
                        or "WILL REMAIN ANONYMOUS" in text.upper()
                    ):
                        prompt_finished = True

                    continue

                gap = (
                    top - previous_top
                    if previous_top is not None
                    else 0
                )

                if gap > 20 and current:
                    comments.append(" ".join(current))
                    current = []

                current.append(text)
                previous_top = top

    if current:
        comments.append(" ".join(current))

    if not prompt_finished:
        raise ValueError("Comment prompt not recognized")

    return comments

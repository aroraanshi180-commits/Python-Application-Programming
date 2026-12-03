"""
GF202566381_P6-Q16.py
Lecture Attendance Register & Defaulter Notices
Concepts: File Handling, Dictionaries & Sets, String Processing, Exception Handling
"""

# ---------- Step 1: write the register exactly as given ----------
REGISTER = """2026-11-02|Python|103,107
2026-11-03|Python|103
2026-11-04|Python|
2026-11-05|Python|103,108,115
2026-11-02|Maths|101,103,107
2026-11-04|Maths|103,107
2026-11-06|Maths|107
2026-11-07|Maths 104
2026-11-09|Maths|102
"""

CLASS_ROLLS = set(range(101, 111))   # {101..110}
THRESHOLD = 75.0                     # minimum attendance %

with open("attendance.txt", "w") as f:
    f.write(REGISTER)

# ---------- Step 2: read and build nested dict ----------
attendance = {}        # {subject: {roll: classes_attended}}
lectures = {}          # {subject: number_of_lectures}
present_sets = {}      # {subject: [set_of_present_rolls_per_lecture]}
warnings = []
skipped = []

with open("attendance.txt") as f:
    for line_no, raw in enumerate(f, start=1):
        line = raw.strip()
        if not line:
            continue
        try:
            parts = line.split("|")
            if len(parts) != 3:
                raise ValueError(f"expected 3 fields separated by '|', got {len(parts)}")
            date, subject, absent_str = (p.strip() for p in parts)
            if not date or not subject:
                raise ValueError("date or subject missing")

            # parse absent rolls (field may be empty)
            absent = set()
            for token in absent_str.split(","):
                token = token.strip()
                if not token:
                    continue
                roll = int(token)                      # may raise ValueError
                if roll not in CLASS_ROLLS:            # Step 3: typo roll
                    warnings.append(f"Line {line_no} ({date}, {subject}): "
                                    f"roll {roll} not in class list - ignored")
                    continue
                absent.add(roll)

            # update counts for this valid lecture
            subj_dict = attendance.setdefault(subject, {r: 0 for r in CLASS_ROLLS})
            lectures[subject] = lectures.get(subject, 0) + 1
            present = CLASS_ROLLS - absent                # set difference
            for r in present:
                subj_dict[r] += 1
            present_sets.setdefault(subject, []).append(present)

        except ValueError as e:                           # Step 3: malformed line
            skipped.append(f"Line {line_no}: '{line}' -> {e}")

# write warnings.log (typos + skipped lines)
with open("warnings.log", "w") as f:
    for w in warnings:
        f.write("WARNING: " + w + "\n")
    for s in skipped:
        f.write("SKIPPED: " + s + "\n")

# ---------- Step 4: defaulter notices ----------
defaulter_lines = []
for subject in sorted(attendance):
    total = lectures[subject]
    for roll in sorted(attendance[subject]):
        attended = attendance[subject][roll]
        pct = attended / total * 100
        if pct < THRESHOLD:
            defaulter_lines.append(
                f"NOTICE: Roll {roll} | {subject} | attended {attended}/{total} "
                f"({pct:.1f}%) - below {THRESHOLD:.0f}%, please meet the HOD.")

with open("defaulters.txt", "w") as f:
    f.write("\n".join(defaulter_lines) + "\n")

# set intersection: present in every lecture of every subject
perfect = set(CLASS_ROLLS)
for subject, sets in present_sets.items():
    for s in sets:
        perfect &= s

# ---------- Output ----------
print("Lectures counted per subject:", lectures)
print("\nAttendance (classes attended):")
for subject in sorted(attendance):
    print(f"  {subject}: {dict(sorted(attendance[subject].items()))}")
print("\n--- warnings.log ---")
print(open("warnings.log").read().rstrip())
print("\n--- defaulters.txt ---")
print(open("defaulters.txt").read().rstrip())
print("\nPerfect attendance in all subjects:", sorted(perfect))

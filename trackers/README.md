# Trackers

`priority-courses.csv` is the priority queue (invented sample rows). `python tools/update_priority.py` refreshes title, year level, term, slot due, slot status, and marks rows `generated` once an active syllabus exists. Hold statuses (`getting_from_faculty`, `not_yet_offered`, `needs_content`, `needs_rematch`, `needs_code_resolve`) are preserved.

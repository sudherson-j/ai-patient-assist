"""Policy and guideline tool for patient-assist (e.g., ECG guidance).
Provides `ecg_guidance(topic: str) -> str` returning short guideline texts.
"""

ECG_GUIDANCE = {
    "preparation": "Ensure the patient is relaxed and supine; clean skin and attach electrodes to standard 12-lead positions.",
    "interpretation": "Look for rate, rhythm, axis, intervals, and ST-T changes. For acute ischemia, look for ST elevation or new LBBB.",
    "safety": "ECG is non-invasive and low-risk; watch for skin irritation from electrodes and ensure infection control when reusing leads.",
}


def ecg_guidance(topic: str) -> str:
    if not topic:
        return "Specify ECG topic: preparation, interpretation, or safety."
    k = topic.strip().lower()
    for t in ECG_GUIDANCE:
        if t in k:
            return ECG_GUIDANCE[t]
    return "No specific ECG guidance found. Try 'preparation', 'interpretation', or 'safety'."

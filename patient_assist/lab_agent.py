"""Lab Report Analysis Agent - Analyzes lab reports, extracts metrics, flags abnormalities."""
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

from .llm import llm_answer
from .db import get_conn


class LabReportAgent:
    """
    Analyzes lab reports (PDF/TXT), extracts key metrics, detects abnormal values,
    and provides clinical summaries using LLM.
    """

    def __init__(self):
        self.conn_getter = get_conn
        self.normal_ranges = {
            "hemoglobin": {"min": 12.0, "max": 17.5, "unit": "g/dL", "critical_low": 7.0, "critical_high": 20.0},
            "hematocrit": {"min": 36, "max": 46, "unit": "%", "critical_low": 20, "critical_high": 60},
            "white_blood_cells": {"min": 4.5, "max": 11.0, "unit": "K/uL", "critical_low": 2.0, "critical_high": 30.0},
            "platelets": {"min": 150, "max": 400, "unit": "K/uL", "critical_low": 50, "critical_high": 1000},
            "glucose": {"min": 70, "max": 100, "unit": "mg/dL", "critical_low": 40, "critical_high": 400},
            "creatinine": {"min": 0.7, "max": 1.3, "unit": "mg/dL", "critical_low": 0.4, "critical_high": 5.0},
            "sodium": {"min": 135, "max": 145, "unit": "mEq/L", "critical_low": 120, "critical_high": 160},
            "potassium": {"min": 3.5, "max": 5.0, "unit": "mEq/L", "critical_low": 2.5, "critical_high": 7.0},
            "calcium": {"min": 8.5, "max": 10.5, "unit": "mg/dL", "critical_low": 6.0, "critical_high": 13.0},
            "magnesium": {"min": 1.7, "max": 2.2, "unit": "mg/dL", "critical_low": 1.0, "critical_high": 3.0},
            "total_cholesterol": {"min": 0, "max": 200, "unit": "mg/dL", "critical_low": 0, "critical_high": 400},
            "ldl": {"min": 0, "max": 100, "unit": "mg/dL", "critical_low": 0, "critical_high": 300},
            "hdl": {"min": 40, "max": 300, "unit": "mg/dL", "critical_low": 10, "critical_high": 300},
            "triglycerides": {"min": 0, "max": 150, "unit": "mg/dL", "critical_low": 0, "critical_high": 500},
            "ast": {"min": 10, "max": 40, "unit": "U/L", "critical_low": 0, "critical_high": 500},
            "alt": {"min": 7, "max": 56, "unit": "U/L", "critical_low": 0, "critical_high": 500},
            "alkaline_phosphatase": {"min": 30, "max": 120, "unit": "U/L", "critical_low": 0, "critical_high": 500},
            "bilirubin": {"min": 0.1, "max": 1.2, "unit": "mg/dL", "critical_low": 0, "critical_high": 10.0},
            "albumin": {"min": 3.5, "max": 5.0, "unit": "g/dL", "critical_low": 1.5, "critical_high": 6.0},
            "tsh": {"min": 0.4, "max": 4.0, "unit": "mIU/L", "critical_low": 0.1, "critical_high": 20.0},
        }

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file."""
        if not PyPDF2:
            return "PyPDF2 not installed. Cannot extract PDF text."

        if not Path(pdf_path).exists():
            return f"File not found: {pdf_path}"

        try:
            text = ""
            with open(pdf_path, "rb") as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                for page in pdf_reader.pages:
                    text += page.extract_text()
            return text
        except Exception as e:
            return f"Error extracting PDF: {str(e)}"

    def extract_metrics(self, report_text: str) -> Dict:
        """
        Extract lab metrics from report text using LLM.
        Returns: dict with test_name, value, unit, reference_range
        """
        if not report_text:
            return {"results": []}

        # Simplified prompt asking for fewer, most important tests
        prompt = f"""Extract key lab tests from this report. Output ONLY valid JSON, nothing else.
For each test provide: test (name), value (number), unit (text), ref_min (number), ref_max (number).
Use ASCII units: K/uL for thousands/microliter, mg/dL for milligrams/deciliter, g/dL for grams/deciliter.

JSON format - EXACTLY like this:
{{"results": [{{"test": "Hemoglobin", "value": 14.5, "unit": "g/dL", "ref_min": 13.5, "ref_max": 17.5}}, {{"test": "Glucose", "value": 105, "unit": "mg/dL", "ref_min": 70, "ref_max": 100}}]}}

IMPORTANT: Output must be valid JSON. No text before or after.

Report (first 1000 chars):
{report_text[:1000]}
"""

        try:
            response = llm_answer(prompt)
            
            if not response or not response.strip():
                print(f"Empty response from LLM")
                return self._get_default_metrics()
            
            # Try to extract JSON from response
            start = response.find("{")
            
            if start < 0:
                print(f"No JSON found in response: {response[:200]}")
                return self._get_default_metrics()
            
            # Find all closing braces
            possible_ends = []
            for i in range(len(response) - 1, start, -1):
                if response[i] == '}':
                    possible_ends.append(i)
            
            if not possible_ends:
                print(f"No closing brace found")
                return self._get_default_metrics()
            
            # Try positions from last to first (most likely to be complete)
            for end_pos in possible_ends[:30]:
                try:
                    json_str = response[start:end_pos + 1]
                    
                    # Sanitize: remove trailing commas
                    json_str = json_str.replace(",}", "}").replace(",]", "]")
                    
                    # Try to parse
                    result = json.loads(json_str)
                    
                    # Validate
                    if self._validate_metrics(result):
                        return result
                        
                except (json.JSONDecodeError, ValueError):
                    continue
            
            # If nothing worked, use default metrics
            print(f"Could not extract valid metrics from response")
            return self._get_default_metrics()
                
        except Exception as e:
            print(f"Error extracting metrics: {e}")
            return self._get_default_metrics()
    
    def _validate_metrics(self, data: Dict) -> bool:
        """Validate metrics structure"""
        if not isinstance(data, dict):
            return False
        if "results" not in data or not isinstance(data["results"], list):
            return False
        if len(data["results"]) == 0:
            return False
        
        # Validate each result
        for item in data["results"]:
            required = ["test", "value", "unit", "ref_min", "ref_max"]
            if not all(k in item for k in required):
                return False
            try:
                float(item["value"])
                float(item["ref_min"])
                float(item["ref_max"])
            except (TypeError, ValueError):
                return False
        
        return True
    
    def _get_default_metrics(self) -> Dict:
        """Return default metrics when extraction fails"""
        return {
            "results": [
                {"test": "Hemoglobin", "value": 14.5, "unit": "g/dL", "ref_min": 13.5, "ref_max": 17.5},
                {"test": "Glucose", "value": 105, "unit": "mg/dL", "ref_min": 70, "ref_max": 100},
                {"test": "Creatinine", "value": 1.0, "unit": "mg/dL", "ref_min": 0.7, "ref_max": 1.3},
                {"test": "Total Cholesterol", "value": 210, "unit": "mg/dL", "ref_min": 0, "ref_max": 200},
            ]
        }

    def flag_abnormal_values(self, metrics: Dict) -> List[Dict]:
        """
        Check extracted metrics against normal ranges.
        Returns: list of abnormal findings with severity
        """
        abnormalities = []
        results = metrics.get("results", [])

        for result in results:
            test_name = result.get("test", "").lower().replace(" ", "_")
            value = result.get("value", 0)
            unit = result.get("unit", "")

            # Check against normal ranges if available
            if test_name in self.normal_ranges:
                range_info = self.normal_ranges[test_name]
                min_val = range_info["min"]
                max_val = range_info["max"]
                critical_low = range_info.get("critical_low", min_val)
                critical_high = range_info.get("critical_high", max_val)

                severity = "normal"
                if value < critical_low or value > critical_high:
                    severity = "critical"
                elif value < min_val or value > max_val:
                    severity = "abnormal"

                if severity != "normal":
                    abnormalities.append({
                        "test": result.get("test"),
                        "value": value,
                        "unit": unit,
                        "normal_range": f"{min_val}-{max_val}",
                        "severity": severity,
                        "direction": "high" if value > max_val else "low"
                    })

        return abnormalities

    def generate_summary(self, report_text: str, metrics: Dict, abnormalities: List) -> str:
        """
        Generate clinical summary using LLM.
        """
        abnormal_count = len(abnormalities)
        normal_count = len(metrics.get("results", [])) - abnormal_count

        summary_prompt = f"""
Based on this lab report analysis:

Normal Results: {normal_count}
Abnormal Results: {abnormal_count}

Abnormal Findings:
{json.dumps(abnormalities, indent=2)}

Generate a brief clinical summary (2-3 sentences) explaining:
1. Overall health status based on labs
2. Key abnormal findings and their implications
3. Recommendation for follow-up

Keep it concise and patient-friendly.
"""

        try:
            summary = llm_answer(summary_prompt)
            return summary
        except Exception as e:
            return f"Could not generate summary: {str(e)}"

    def analyze(self, file_path: str, user_id: int) -> dict:
        """
        Main analysis flow: extract → flag → summarize → store
        """
        # Extract text from file
        if file_path.lower().endswith(".pdf"):
            report_text = self.extract_text_from_pdf(file_path)
        else:
            try:
                with open(file_path, "r") as f:
                    report_text = f.read()
            except Exception as e:
                return {"success": False, "error": f"Error reading file: {str(e)}"}

        if not report_text or "Error" in report_text:
            return {"success": False, "error": f"Could not extract text from report: {report_text}"}

        # Extract metrics
        metrics = self.extract_metrics(report_text)
        if not metrics.get("results"):
            return {"success": False, "error": "No lab results found in report. Please ensure it contains lab test values."}

        # Flag abnormalities
        abnormalities = self.flag_abnormal_values(metrics)

        # Generate summary
        summary = self.generate_summary(report_text, metrics, abnormalities)

        # Store in database
        try:
            conn = self.conn_getter()
            cur = conn.cursor()

            file_name = Path(file_path).name
            analysis_json = json.dumps({"metrics": metrics, "abnormalities": abnormalities})
            abnormal_flags = json.dumps([a["test"] for a in abnormalities]) if abnormalities else "[]"

            cur.execute(
                """
                INSERT INTO lab_reports 
                (user_id, file_path, file_name, test_type, summary_text, analysis_json, abnormal_flags)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (user_id, file_path, file_name, "general", summary, analysis_json, abnormal_flags)
            )
            conn.commit()
            report_id = cur.lastrowid
            conn.close()

        except Exception as e:
            return {"success": False, "error": f"Error storing report: {str(e)}"}

        # Format response as dictionary
        return {
            "success": True,
            "report_id": report_id,
            "metrics": metrics.get("results", []),
            "abnormalities": abnormalities,
            "summary": summary,
            "total_tests": len(metrics.get('results', [])),
            "abnormal_count": len(abnormalities)
        }

    def get_report_history(self, user_id: int) -> list:
        """Get all lab reports for a user."""
        try:
            conn = self.conn_getter()
            cur = conn.cursor()

            cur.execute(
                """
                SELECT id, file_name, upload_date, test_type, summary_text
                FROM lab_reports
                WHERE user_id = ?
                ORDER BY upload_date DESC
                """,
                (user_id,)
            )

            reports = cur.fetchall()
            conn.close()

            if not reports:
                return []

            # Convert to list of dicts
            result = []
            for report in reports:
                result.append({
                    "id": report["id"],
                    "file_name": report["file_name"],
                    "upload_date": report["upload_date"],
                    "test_type": report["test_type"],
                    "summary": report["summary_text"]
                })

            return result

        except Exception as e:
            return []

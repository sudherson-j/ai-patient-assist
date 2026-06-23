"""Policy manager - reads hospital, insurance, and ECG policies from PDF files."""
import os
from pathlib import Path
from typing import List, Dict, Optional

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None


class PolicyManager:
    """
    Manages hospital policies, insurance policies, and ECG policies from PDF files.
    Reads PDFs from docs/ folder and provides semantic search via LLM.
    """

    def __init__(self):
        # Path to docs folder
        self.docs_path = Path(__file__).parent.parent / "docs"
        self.docs_path.mkdir(exist_ok=True)

        # Expected policy files (try PDF first, fall back to TXT)
        self.policy_files = {
            "hospital": {"pdf": self.docs_path / "hospital_policy.pdf", "txt": self.docs_path / "hospital_policy.txt"},
            "insurance": {"pdf": self.docs_path / "insurance_policy.pdf", "txt": self.docs_path / "insurance_policy.txt"},
            "ecg": {"pdf": self.docs_path / "ecg_policy.pdf", "txt": self.docs_path / "ecg_policy.txt"},
        }

        # Cache extracted text
        self._cache = {}

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file."""
        if not PyPDF2:
            return "PyPDF2 not installed. Cannot extract PDF text."

        if not os.path.exists(pdf_path):
            return f"PDF not found: {pdf_path}"

        try:
            text = ""
            with open(pdf_path, "rb") as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                for page in pdf_reader.pages:
                    text += page.extract_text()
            return text
        except Exception as e:
            return f"Error extracting PDF: {str(e)}"

    def load_policy(self, policy_type: str) -> str:
        """
        Load policy text from PDF or TXT file.
        
        Args:
            policy_type: 'hospital', 'insurance', or 'ecg'
        
        Returns:
            Extracted text from PDF/TXT or sample text if file not found
        """
        if policy_type not in self.policy_files:
            return f"Unknown policy type: {policy_type}"

        # Return from cache if available
        if policy_type in self._cache:
            return self._cache[policy_type]

        files = self.policy_files[policy_type]
        
        # Try PDF first
        if files["pdf"].exists():
            text = self.extract_text_from_pdf(str(files["pdf"]))
            if text and "Error" not in text and "not installed" not in text:
                self._cache[policy_type] = text
                return text

        # Try TXT file
        if files["txt"].exists():
            try:
                with open(files["txt"], "r") as f:
                    text = f.read()
                self._cache[policy_type] = text
                return text
            except Exception as e:
                return f"Error reading TXT file: {str(e)}"

        # Return sample text if no file found
        sample_text = self._get_sample_policy(policy_type)
        self._cache[policy_type] = sample_text
        return sample_text

    def _get_sample_policy(self, policy_type: str) -> str:
        """Return sample policy text when PDF not available."""
        samples = {
            "hospital": """
HOSPITAL ADMISSION POLICY

1. EMERGENCY ADMISSION
   - For life-threatening conditions, present ID and insurance card
   - Immediate registration required
   - Contact emergency department at 555-1000

2. SCHEDULED ADMISSION
   - Admit 2 hours before appointment
   - Bring ID, insurance, and medical records
   - Pre-registration available online at www.hospital.com

3. VISITING HOURS
   - General wards: 9 AM - 8 PM daily
   - ICU: 11 AM - 1 PM and 4 PM - 6 PM
   - Limit 2 visitors at a time

4. CANCELLATION POLICY
   - Cancel appointments 24 hours before
   - Late cancellations charged as no-show fee ($50)
   - Emergency cancellations: Call directly

5. INFECTION CONTROL
   - Masks required in ICU and isolation wards
   - Hand sanitizer available at entry
   - No children under 12 in ICU
""",
            "insurance": """
INSURANCE COVERAGE POLICY

1. COVERAGE TYPES
   - HMO: Health Maintenance Organization
   - PPO: Preferred Provider Organization
   - HDHP: High Deductible Health Plan

2. CLAIM FILING
   - File claims within 30 days of service
   - Provide itemized bill and receipts
   - Submit to: claims@insurance.com

3. PRE-AUTHORIZATION
   - Required for elective surgeries
   - Contact insurance 10 days before procedure
   - 24-hour response time guaranteed

4. DEDUCTIBLES & COPAYS
   - Deductible applies once per year
   - Copay varies by service type
   - Out-of-pocket maximum: $8000

5. CLAIM STATUS
   - Check status online at www.insurance.com
   - Call 1-800-CLAIMS-1 for support
   - Average processing time: 5-7 business days
""",
            "ecg": """
ECG (ELECTROCARDIOGRAM) PROCEDURE POLICY

1. PROCEDURE DESCRIPTION
   - Non-invasive heart monitoring test
   - Takes 5-10 minutes
   - No pain or discomfort

2. PREPARATION
   - Wear loose-fitting clothing
   - Avoid heavy meals 2 hours before
   - Remove jewelry and watches

3. PROCEDURE STEPS
   - 10-12 electrodes placed on chest, arms, legs
   - Relax and lie still for 2-5 minutes
   - Automatic recording of heart electrical activity

4. RESULTS
   - Results available within 24 hours
   - Doctor will review and explain
   - Additional tests may be recommended

5. COST
   - Copay: $25-50 depending on insurance
   - Lab fee: $100-150 (before insurance)
   - Pre-authorization: Usually not required
""",
        }
        return samples.get(policy_type, "Policy not found")

    def search_policy(self, policy_type: str, query: str) -> str:
        """
        Search within a specific policy using semantic search (LLM-based).
        
        Args:
            policy_type: 'hospital', 'insurance', or 'ecg'
            query: Search query
        
        Returns:
            Relevant policy information
        """
        from .llm import llm_answer

        policy_text = self.load_policy(policy_type)

        # Use LLM to search and answer from policy text
        search_prompt = f"""
        Policy Text:
        {policy_text}

        Question: {query}

        Please answer the question based on the policy text above. 
        If the information is not in the policy, say so clearly.
        Keep answer concise and relevant.
        """

        answer = llm_answer(search_prompt)
        return answer

    def get_all_policies(self) -> Dict[str, str]:
        """Load and return all policies."""
        return {
            "hospital": self.load_policy("hospital"),
            "insurance": self.load_policy("insurance"),
            "ecg": self.load_policy("ecg"),
        }

    def list_available_policies(self) -> List[str]:
        """List all available policies."""
        available = []
        for policy_type, files in self.policy_files.items():
            if files["pdf"].exists():
                available.append(f"{policy_type.upper()}: ✅ PDF")
            elif files["txt"].exists():
                available.append(f"{policy_type.upper()}: ✅ TXT")
            else:
                available.append(f"{policy_type.upper()}: 📄 (using sample)")
        return available

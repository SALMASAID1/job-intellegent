# France Travail job spider implementation
# Features to implement:
# - France Travail API integration
# - Search parameter handling (keywords, location, contract type)
# - Job listing retrieval with pagination
# - Individual job posting extraction
# - Company profile data collection
# - Salary information parsing
# - Skills and requirements extraction
# - Geographic data normalization (French regions/departments)
# - Duplicate detection and filtering
# - OAuth authentication handling


"""
France Travail API Test Script
Tests authentication and job search functionality
"""
import requests
import sys
import json
from typing import Optional, Dict, List


# Configuration
class FranceTravailConfig:
    CLIENT_ID = 'PAR_jobintelligentproject_8d6242eeafa4704112394e58bf8fe92461f6b9d1cba2b599744ad50e8d83fc91'
    CLIENT_SECRET = '76ad1b43c8a842658d7b3656b7d960080aaa3db03adabeb07e59a0f0b7b9bf09'
    AUTH_URL = "https://entreprise.francetravail.fr/connexion/oauth2/access_token?realm=/partenaire"
    API_URL = "https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search"
    SCOPE = "api_offresdemploiv2 o2dsoffre"


class FranceTravailClient:
    """Client for France Travail API"""

    def __init__(self):
        self.config = FranceTravailConfig()
        self.token = None

    def authenticate(self) -> bool:
        """Authenticate and get access token"""
        print("--- Authenticating with France Travail API ---")

        auth_data = {
            'grant_type': 'client_credentials',
            'client_id': self.config.CLIENT_ID,
            'client_secret': self.config.CLIENT_SECRET,
            'scope': self.config.SCOPE
        }

        try:
            response = requests.post(
                self.config.AUTH_URL,
                data=auth_data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                timeout=10
            )

            if response.status_code == 200:
                self.token = response.json().get('access_token')
                if self.token:
                    print(f"[OK] Authentication successful! Token: {self.token[:10]}...")
                    return True
                else:
                    print("[ERROR] No access token in response")
                    return False
            else:
                print(f"[ERROR] Authentication failed: {response.status_code}")
                print(f"Response: {response.text}")
                return False

        except requests.exceptions.ConnectionError as e:
            print(f"[ERROR] Connection failed: {e}")
            return False
        except requests.exceptions.Timeout:
            print("[ERROR] Request timed out")
            return False
        except Exception as e:
            print(f"[ERROR] Unexpected error: {e}")
            return False

    def search_jobs(self, keywords: str = "Data Scientist", max_results: int = 5,
                    location: Optional[str] = None, contract_type: Optional[str] = None) -> Optional[List[Dict]]:
        """
        Search for jobs using France Travail API

        Args:
            keywords: Search keywords
            max_results: Maximum number of results to return
            location: Location filter (e.g., "Paris", "75")
            contract_type: Contract type (CDI, CDD, MIS, etc.)

        Returns:
            List of job dictionaries or None if failed
        """
        if not self.token:
            print("[ERROR] Not authenticated. Call authenticate() first.")
            return None

        print(f"\n--- Searching for jobs: '{keywords}' ---")

        headers = {
            'Authorization': f'Bearer {self.token}',
            'Accept': 'application/json'
        }

        params = {
            'motsCles': keywords,
            'range': f'0-{max_results - 1}'
        }

        if location:
            params['commune'] = location

        if contract_type:
            params['typeContrat'] = contract_type

        try:
            response = requests.get(
                self.config.API_URL,
                headers=headers,
                params=params,
                timeout=15
            )

            if response.status_code in [200, 206]:  # 206 = Partial Content (paginated)
                data = response.json()
                jobs = data.get('resultats', [])
                print(f"[OK] Found {len(jobs)} jobs\n")
                return jobs
            else:
                print(f"[ERROR] API request failed: {response.status_code}")
                print(f"Response: {response.text[:200]}")
                return None

        except requests.exceptions.ConnectionError as e:
            print(f"[ERROR] Connection failed: {e}")
            return None
        except requests.exceptions.Timeout:
            print("[ERROR] Request timed out")
            return None
        except Exception as e:
            print(f"[ERROR] Unexpected error: {e}")
            return None


def display_job_details(jobs: List[Dict]) -> None:
    """Display detailed information for each job"""
    for idx, job in enumerate(jobs, 1):
        print(f"{'='*80}")
        print(f"JOB #{idx}: {job.get('intitule', 'N/A')}")
        print(f"{'='*80}")

        # Company
        entreprise = job.get('entreprise', {})
        print(f"Company: {entreprise.get('nom', 'N/A')}")

        # Location
        lieu = job.get('lieuTravail', {})
        location_str = lieu.get('libelle', 'N/A')
        if lieu.get('codePostal'):
            location_str = f"{location_str} ({lieu.get('codePostal')})"
        print(f"Location: {location_str}")

        # Contract type
        print(f"Contract: {job.get('typeContratLibelle', 'N/A')}")

        # Experience
        exp = job.get('experienceLibelle', 'N/A')
        print(f"Experience: {exp}")

        # Salary
        salaire = job.get('salaire', {})
        if salaire:
            print(f"Salary: {salaire.get('libelle', 'Not specified')}")
        else:
            print("Salary: Not specified")

        # Working hours
        duree = job.get('dureeTravailLibelleConverti', 'N/A')
        print(f"Working hours: {duree}")

        # Qualification
        print(f"Qualification: {job.get('qualificationLibelle', 'N/A')}")

        # Sector
        secteur = job.get('secteurActiviteLibelle', 'N/A')
        print(f"Sector: {secteur}")

        # Skills/Competences
        competences = job.get('competences', [])
        if competences:
            print(f"\nKey skills:")
            for comp in competences[:5]:  # Show top 5 skills
                exigence = comp.get('exigence', '')
                exigence_label = " (Required)" if exigence == "E" else " (Desired)" if exigence == "S" else ""
                print(f"  - {comp.get('libelle', 'N/A')}{exigence_label}")

        # Formations
        formations = job.get('formations', [])
        if formations:
            print(f"\nEducation:")
            for form in formations:
                niveau = form.get('niveauLibelle', 'N/A')
                exigence = " (Required)" if form.get('exigence') == "E" else ""
                print(f"  - {niveau}{exigence}")

        # Description preview
        description = job.get('description', '')
        if description:
            # Clean up description
            desc_clean = description.replace('\n', ' ').replace('\r', ' ')
            desc_clean = ' '.join(desc_clean.split())  # Remove extra spaces
            desc_preview = desc_clean[:400]
            print(f"\nDescription:\n{desc_preview}...")

        # Dates
        date_creation = job.get('dateCreation', 'N/A')
        if date_creation != 'N/A' and len(date_creation) >= 10:
            print(f"\nPosted: {date_creation[:10]}")

        # Number of positions
        nb_postes = job.get('nombrePostes', 1)
        if nb_postes > 1:
            print(f"Positions available: {nb_postes}")

        # Application details
        contact = job.get('contact', {})
        url = contact.get('urlPostulation') or job.get('origineOffre', {}).get('urlOrigine', 'N/A')
        print(f"\nApply: {url}")

        # Job ID for reference
        print(f"Job ID: {job.get('id', 'N/A')}")

        print()


def save_jobs_to_file(jobs: List[Dict], filename: str = "jobs_output.json") -> None:
    """Save jobs data to JSON file"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
        print(f"[OK] Jobs saved to {filename}")
    except Exception as e:
        print(f"[ERROR] Failed to save jobs: {e}")


def main():
    """Main test function"""
    # Initialize client
    client = FranceTravailClient()

    # Authenticate
    if not client.authenticate():
        print("\n[FAILED] Authentication failed. Exiting.")
        sys.exit(1)

    # Search for jobs
    jobs = client.search_jobs(
        keywords="Data Scientist",
        max_results=10,
        location=None,  # Can add location like "Paris" or "75"
        contract_type=None  # Can filter by "CDI", "CDD", etc.
    )

    if jobs:
        # Display results
        display_job_details(jobs)

        # Save to file
        save_jobs_to_file(jobs, "test_jobs_output.json")

        print(f"\n[SUCCESS] Test completed! Found and displayed {len(jobs)} jobs.")
    else:
        print("\n[FAILED] No jobs found or search failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
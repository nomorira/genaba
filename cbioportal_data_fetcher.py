import requests
import json
import sys

def get_studies():
    """Fetches all studies from cBioPortal."""
    url = "https://www.cbioportal.org/api/studies"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching studies: {e}")
        return None

def find_study_id(studies, cancer_type):
    """Finds a study ID for a given cancer type."""
    for study in studies:
        if cancer_type in study.get('name', '').lower():
            return study.get('studyId')
    return None

def get_samples(study_id):
    """Fetches all samples for a given study."""
    url = f"https://www.cbioportal.org/api/studies/{study_id}/samples"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching samples: {e}")
        return None

def get_clinical_data(study_id, sample_id):
    """Fetches clinical data for a given sample."""
    url = f"https://www.cbioportal.org/api/studies/{study_id}/samples/{sample_id}/clinical-data"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching clinical data: {e}")
        return None

def get_mutation_profile_id(study_id):
    """Finds the mutation molecular profile ID for a study."""
    url = f"https://www.cbioportal.org/api/studies/{study_id}/molecular-profiles"
    try:
        response = requests.get(url)
        response.raise_for_status()
        profiles = response.json()
        for profile in profiles:
            if profile.get('molecularAlterationType') == 'MUTATION_EXTENDED':
                return profile.get('molecularProfileId')
    except requests.exceptions.RequestException as e:
        print(f"Error fetching molecular profiles: {e}")
    return None

def get_mutations(mutation_profile_id, sample_id):
    """Fetches mutation data for a given sample and molecular profile."""
    url = "https://www.cbioportal.org/api/mutations/fetch?projection=DETAILED"
    mutation_filter = {
        "sampleMolecularIdentifiers": [
            {
                "molecularProfileId": mutation_profile_id,
                "sampleId": sample_id
            }
        ]
    }
    try:
        response = requests.post(url, json=mutation_filter)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching mutations: {e}")
        return None

def main():
    """Main function to fetch and display cBioPortal data."""
    cancer_type = "ovarian"

    print(f"Searching for '{cancer_type}' cancer studies...")
    studies = get_studies()
    if not studies:
        return

    study_id = find_study_id(studies, cancer_type)
    if not study_id:
        print(f"No study found for '{cancer_type}' cancer.")
        return

    print(f"Found study: {study_id}")

    samples = get_samples(study_id)
    if not samples:
        print(f"No samples found for study: {study_id}")
        return

    print(f"Found {len(samples)} samples for study {study_id}. Showing the first 5.")

    mutation_profile_id = get_mutation_profile_id(study_id)
    if not mutation_profile_id:
        print("  No mutation profile found for this study.")
        return

    for sample in samples[:5]:
        sample_id = sample.get('sampleId')
        print(f"\n--- Data for Sample ID: {sample_id} ---")

        print("  --- Clinical Data ---")
        clinical_data = get_clinical_data(study_id, sample_id)
        if clinical_data:
            for data in clinical_data:
                print(f"    {data.get('clinicalAttributeId')}: {data.get('value')}")
        else:
            print("    No clinical data found.")

        print("\n  --- Genomic Data (Mutations) ---")
        mutations = get_mutations(mutation_profile_id, sample_id)
        if mutations:
            for mutation in mutations:
                gene = mutation.get('gene', {})
                print(f"    Gene: {gene.get('hugoGeneSymbol')}, Type: {mutation.get('mutationType')}, Change: {mutation.get('proteinChange')}")
        else:
            print("    No mutation data found.")

if __name__ == "__main__":
    main()

import pandas as pd
from supabase import create_client

# --- CONFIGURATION ---
# Replace these with the actual strings you copied from Supabase
SUPABASE_URL = "https://xplmxwmfxpbjqxrrfwkj.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InhwbG14d21meHBianF4cnJmd2tqIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQ1OTY5MTQsImV4cCI6MjA5MDE3MjkxNH0.HjH6PYquNqpNBFOaexN7hVF62wUhxwKT4BjJ5mOL0Es" 

# Path to the Excel file the clinic's system generates
LOCAL_FILE_PATH = "C:\Users\CRIS\OneDrive\Desktop\Metro\Forecasting\diagnosis_analysis_trending.xlsx" 

def sync_data_to_cloud():
    try:
        # 1. Initialize Supabase Client
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

        # 2. Load Local Excel Data
        df = pd.read_excel(LOCAL_FILE_PATH)
        
        # Ensure 'disease_name' matches your Supabase column name exactly
        # If your Excel has different headers, rename them here:
        # df = df.rename(columns={'Disease Name': 'disease_name'})

        # 3. Convert Data to List of Dictionaries
        # This is the format Supabase requires
        data_to_upload = df.to_dict(orient='records')

        # 4. Push to Supabase
        # .upsert() is powerful: it updates existing rows or adds new ones
        # It relies on the 'id' or a unique column to decide
        result = supabase.table("patient_logs").upsert(data_to_upload).execute()
        
        print(f"✅ Successfully synced {len(data_to_upload)} diseases to the cloud.")

    except Exception as e:
        print(f"❌ Sync Failed: {e}")

if __name__ == "__main__":
    sync_data_to_cloud()
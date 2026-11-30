"""Check database connectivity without printing user data or credentials."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.core.supabase import create_admin_client
if __name__ == '__main__':
    try:
        create_admin_client().table('users').select('user_id').limit(1).execute()
        print('Database connection OK')
    except Exception as exc:
        print('Database connection failed:',type(exc).__name__)
        sys.exit(1)

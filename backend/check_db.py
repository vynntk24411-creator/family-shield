
import traceback
from app.core.supabase import create_admin_client


def main():
    try:
        print("Creating Supabase client...")
        supabase = create_admin_client()

        print("Connecting to database...")

        response = (
            supabase.table("users")
            .select("user_id, display_name")
            .execute()
        )

        print("Database connection successful!")
        print("Users found:", len(response.data))

        for user in response.data:
            print(user["display_name"])

    except Exception as error:
        print("Database connection failed!")
        print("Error type:", type(error).__name__)
        print("Error details:", str(error))
        traceback.print_exc()


if __name__ == "__main__":
    main()

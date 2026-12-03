
from supabase import create_client, Client
from supabase.client import ClientOptions
from app.core.config import settings


def create_auth_client() -> Client:
    return create_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_PUBLISHABLE_KEY,
        options=ClientOptions(
            auto_refresh_token=False,
            persist_session=False
        )
    )


def create_admin_client() -> Client:
    return create_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_SECRET_KEY,
        options=ClientOptions(
            auto_refresh_token=False,
            persist_session=False
        )
    )

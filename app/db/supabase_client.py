"""
Supabase Python client wrapper.

Usage:
    from app.db.supabase_client import supabase_client

    response = supabase_client.table("jobs").select("*").execute()

SQLAlchemy is still used for type-safe ORM queries; this client is available
for quick Supabase-native operations (e.g., storage, Auth, Realtime).
"""
from supabase import create_client, Client
from app.core.config import settings

supabase_client: Client | None = None

if settings.SUPABASE_URL and settings.SUPABASE_KEY:
    supabase_client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)

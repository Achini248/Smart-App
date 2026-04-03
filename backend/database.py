# backend/database.py
# Smart Harvest — Firebase Admin SDK Initialisation

import os
import firebase_admin
from firebase_admin import credentials, firestore, auth, messaging
from flask import g

_db = None


def init_firebase(app) -> None:
    """Initialise Firebase Admin SDK once at startup."""
    global _db

    if firebase_admin._apps:
        _db = firestore.client()
        return

    # Use absolute path for credentials relative to this file's directory (backend/)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    default_cred = os.path.join(base_dir, "serviceAccountKey.json")
    cred_path = app.config.get("FIREBASE_CREDENTIALS", default_cred)

    try:
        if cred_path and os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            app.logger.info(f"✅ Firebase initialised successfully with: {cred_path}")
        else:
            app.logger.warning(f"⚠️  Credentials file not found at: {cred_path}. Falling back to Default Credentials.")
            firebase_admin.initialize_app()
            app.logger.info("✅ Firebase initialised with Application Default Credentials")
        
        _db = firestore.client()
        app.logger.info("✅ Firestore client ready for Smart Harvest")
    except Exception as e:
        app.logger.error(f"❌ Firebase Initialisation FAILED: {str(e)}")
        raise e


def get_db():
    """Return the Firestore client bound to the current request context."""
    if "db" not in g:
        if _db is None:
            raise RuntimeError("Firestore not initialised. Call init_firebase() first.")
        g.db = _db
    return g.db


def verify_firebase_token(id_token: str) -> dict:
    """
    Verify a Firebase ID token sent from the Flutter app.
    Returns the decoded token payload (uid, email, role claim, etc.)
    Raises firebase_admin.auth.InvalidIdTokenError on failure.
    """
    return auth.verify_id_token(id_token)


def send_push_notification(token: str, title: str, body: str, data: dict = None) -> str:
    """
    Send a single FCM push notification.
    Returns the FCM message ID.
    """
    message = messaging.Message(
        notification=messaging.Notification(title=title, body=body),
        data={str(k): str(v) for k, v in (data or {}).items()},
        token=token,
    )
    return messaging.send(message)


def send_push_to_topic(topic: str, title: str, body: str, data: dict = None) -> str:
    """Send a push notification to all subscribers of a topic."""
    message = messaging.Message(
        notification=messaging.Notification(title=title, body=body),
        data={str(k): str(v) for k, v in (data or {}).items()},
        topic=topic,
    )
    return messaging.send(message)

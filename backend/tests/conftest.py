import os, sys, pytest
from unittest.mock import MagicMock

# ---- ENABLE backend/app imports ----
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
sys.path.insert(0, ROOT)

os.environ["PYTEST_RUNNING"] = "1"
os.makedirs("output", exist_ok=True)


# ---- Block ChatAgent completely (stops credentials.json) ----
import builtins
_real_import = builtins.__import__

def patched_import(name, *args, **kwargs):
    if name.startswith("application.chatagent.agent"):
        print("🚫 ChatAgent blocked (no credentials.json)")
        return MagicMock()
    return _real_import(name, *args, **kwargs)

builtins.__import__ = patched_import


# ---- LOAD FLASK APP + YOUR routes.py ----
@pytest.fixture(scope="session", autouse=True)
def app_context():
    from app import app
    
    import application.routes   # <-- YOUR LOGIN ROUTES

    app.config["TESTING"] = True
    
    ctx = app.app_context()
    ctx.push()
    yield
    ctx.pop()


# ---- CLIENT FIXTURE ----
@pytest.fixture()
def client():
    from app import app
    return app.test_client()

try:
    import auth
    print("auth imported successfully")
except ImportError as e:
    print(f"auth import failed: {e}")

try:
    import database
    print("database imported successfully")
except ImportError as e:
    print(f"database import failed: {e}")

try:
    import iyzipay
    print("iyzipay imported successfully")
except ImportError as e:
    print(f"iyzipay import failed: {e}")

try:
    from tasks import TASKS
    print("tasks imported successfully")
except ImportError as e:
    print(f"tasks import failed: {e}")

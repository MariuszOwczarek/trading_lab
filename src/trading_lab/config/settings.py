from dotenv import load_dotenv
from decimal import Decimal
import os

load_dotenv()
api_key = os.getenv("DATACEDAR_API_KEY")

if not api_key:
    raise RuntimeError("Missing DATACEDAR_API_KEY environment variable")

INITIAL_CAPITAL = Decimal("10000")
RISK_PERCENTAGE = Decimal("1")
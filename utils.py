import random
import re

def generate_ifsc_code(branch: str) -> str:
    letters = re.sub(r"[^A-Za-z]", "",branch or "BANK").upper()
    letters = (letters + "XXXX")[:4]
    digits = "".join(random.choices("0123456789",k=6))
    return f"{letters}0{digits}"

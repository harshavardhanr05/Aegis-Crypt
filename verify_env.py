# verify_env.py — run this first before anything else
import sys

checks = []

try:
    import oqs
    kem = oqs.KeyEncapsulation('Kyber768')
    checks.append(("oqs + Kyber768", True, f"version: {oqs.__version__ if hasattr(oqs, '__version__') else 'ok'}"))
except Exception as e:
    checks.append(("oqs + Kyber768", False, str(e)))

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives import hashes
    checks.append(("cryptography", True, "AESGCM + HKDF available"))
except Exception as e:
    checks.append(("cryptography", False, str(e)))

try:
    import streamlit
    checks.append(("streamlit", True, f"version: {streamlit.__version__}"))
except Exception as e:
    checks.append(("streamlit", False, str(e)))

try:
    import plotly
    checks.append(("plotly", True, f"version: {plotly.__version__}"))
except Exception as e:
    checks.append(("plotly", False, str(e)))

try:
    import pandas
    checks.append(("pandas", True, f"version: {pandas.__version__}"))
except Exception as e:
    checks.append(("pandas", False, str(e)))

print("\n=== AegisCrypt Environment Verification ===")
all_pass = True
for name, ok, detail in checks:
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] {name}: {detail}")
    if not ok:
        all_pass = False

print()
if all_pass:
    print("All checks passed. AegisCrypt is ready to run.")
else:
    print("One or more checks FAILED. Install missing dependencies before proceeding.")
    sys.exit(1)

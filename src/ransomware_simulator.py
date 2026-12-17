"""Safe ransomware-behavior simulation for disposable fixture files only.

The program creates its own test files under ./workspace/fixtures and refuses
paths supplied by the user. It never traverses arbitrary directories.
"""
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

BASE_DIR = Path(__file__).resolve().parent.parent
FIXTURE_DIR = BASE_DIR / "workspace" / "fixtures"
KEY_FILE = BASE_DIR / "workspace" / "recovery.key"
NOTE_FILE = BASE_DIR / "workspace" / "README_RECOVERY.txt"

SAMPLES = {
    "customer-notes.txt": "Fictional customer notes. No real personal data.\n",
    "project-plan.txt": "Example project plan for the malware-awareness lab.\n",
    "invoice-demo.txt": "DEMO INVOICE — NOT A REAL BILL.\n",
}


def prepare_fixtures() -> None:
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    for name, content in SAMPLES.items():
        path = FIXTURE_DIR / name
        if not path.exists() and not path.with_suffix(path.suffix + ".locked").exists():
            path.write_text(content, encoding="utf-8")
    print(f"Fixture directory: {FIXTURE_DIR}")


def encrypt_fixtures() -> None:
    prepare_fixtures()
    if KEY_FILE.exists():
        raise SystemExit("A recovery key already exists. Recover first or archive the current lab workspace.")
    key = Fernet.generate_key()
    cipher = Fernet(key)
    changed = 0
    for path in sorted(FIXTURE_DIR.glob("*.txt")):
        if path.name.endswith(".locked"):
            continue
        encrypted_path = path.with_suffix(path.suffix + ".locked")
        encrypted_path.write_bytes(cipher.encrypt(path.read_bytes()))
        path.unlink()
        changed += 1
    if changed == 0:
        raise SystemExit("No plaintext fixture files found. Run prepare or recover first.")
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    KEY_FILE.write_bytes(key)
    NOTE_FILE.write_text(
        "SIMULATED RANSOM NOTE\n\n"
        "This is a harmless training exercise. Only files created in this lab's\n"
        "workspace/fixtures directory were processed. No real files were touched.\n\n"
        "To recover, run: python src/ransomware_simulator.py recover\n"
        "Keep recovery.key in this lab workspace.\n",
        encoding="utf-8",
    )
    print(f"Encrypted {changed} fixture file(s). Recovery key: {KEY_FILE}")
    print(f"Training note: {NOTE_FILE}")


def recover_fixtures() -> None:
    if not KEY_FILE.is_file():
        raise SystemExit("Recovery key not found. Nothing to recover.")
    cipher = Fernet(KEY_FILE.read_bytes())
    recovered = 0
    for path in sorted(FIXTURE_DIR.glob("*.txt.locked")):
        try:
            plaintext = cipher.decrypt(path.read_bytes())
        except InvalidToken as exc:
            raise SystemExit(f"Invalid recovery key for {path.name}; file left untouched.") from exc
        original = path.with_suffix("")
        original.write_bytes(plaintext)
        path.unlink()
        recovered += 1
    if recovered == 0:
        print("No encrypted fixtures found.")
        return
    KEY_FILE.unlink()
    NOTE_FILE.unlink(missing_ok=True)
    print(f"Recovered {recovered} fixture file(s).")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Safe ransomware behavior simulator")
    parser.add_argument("action", choices=("prepare", "encrypt", "recover"))
    action = parser.parse_args().action
    {"prepare": prepare_fixtures, "encrypt": encrypt_fixtures, "recover": recover_fixtures}[action]()

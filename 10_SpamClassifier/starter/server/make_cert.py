"""Make a self-signed certificate for the server (run once). Needs the openssl program."""
import shutil
import subprocess
import sys


def make_cert(cert_path, key_path, host="127.0.0.1"):
    if shutil.which("openssl") is None:
        sys.exit("openssl not found - on Windows it comes with Git: C:\\Program Files\\Git\\usr\\bin")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "365",
                    "-keyout", str(key_path), "-out", str(cert_path), "-subj", "/CN=SpamClassifier",
                    "-addext", f"subjectAltName=IP:{host},DNS:localhost"],
                   check=True, capture_output=True)


if __name__ == "__main__":
    sys.path.insert(0, ".")
    import config
    s = config.CFG["server"]
    make_cert(s["cert"], s["key"], sys.argv[1] if len(sys.argv) > 1 else s["host"])
    print("wrote", s["cert"], "and", s["key"])

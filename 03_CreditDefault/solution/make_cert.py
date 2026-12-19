"""Make the server's self-signed certificate once:  python make_cert.py [server-ip]"""
import shutil
import subprocess
import sys

import config


def make_cert(cert, key, host="127.0.0.1"):
    if shutil.which("openssl") is None:
        sys.exit("openssl not found - on Windows it comes with Git: C:\\Program Files\\Git\\usr\\bin")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "365",
                    "-keyout", str(key), "-out", str(cert), "-subj", "/CN=CreditDefault",
                    "-addext", f"subjectAltName=IP:{host},DNS:localhost"],
                   check=True, capture_output=True)


if __name__ == "__main__":
    make_cert(config.CERT, config.KEY, sys.argv[1] if len(sys.argv) > 1 else config.HOST)
    print("wrote", config.CERT, "and", config.KEY)

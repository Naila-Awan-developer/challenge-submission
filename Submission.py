
import time
import struct
import hmac
import hashlib
import base64
import argparse
import json
import sys

try:
    import requests
except ImportError:
    print("The requests library is required. Install it with: pip install requests")
    sys.exit(1)

API_URL = "https://api.challenge.hennge.com/challenges/backend-recursion/004"
SHARED_SECRET_SUFFIX = "HENNGECHALLENGE004"
TOTP_DIGITS = 10
TIME_STEP = 30


def generate_totp_sha512(shared_secret: str, digits: int = TOTP_DIGITS, timestep: int = TIME_STEP) -> str:

    T = int(time.time()) // timestep
    msg = struct.pack(">Q", T)
    h = hmac.new(shared_secret.encode('ascii'), msg, hashlib.sha512).digest()
    offset = h[-1] & 0x0F
    code_int = ((h[offset] & 0x7f) << 24) | ((h[offset + 1] & 0xff) << 16) | ((h[offset + 2] & 0xff) << 8) | (h[offset + 3] & 0xff)

    otp = code_int % (10 ** digits)
    return str(otp).zfill(digits)
def build_auth_header(email: str, totp: str) -> str:
    raw = f"{email}:{totp}".encode('utf-8')
    return 'Basic ' + base64.b64encode(raw).decode('ascii')

def submit_solution(email: str = 'kh400121@gmail.com', gist_url: str = 'https://gist.github.com/Naila-Awan-developer/d0d8cb8d161938818503113532fb58d5', language: str = 'python') -> requests.Response:


    if language.lower() not in ('python' , 'golang'):
        raise ValueError("solution_language must be 'python or golang' ")

    payload = {
        "github_url": gist_url,
        "contact_email": email,
        "solution_language": language.lower()
    }

    shared_secret = email + SHARED_SECRET_SUFFIX
    totp = generate_totp_sha512(shared_secret)

    headers = {
        'Content-Type': 'application/json',
        'Authorization': build_auth_header(email, totp)
    }

    resp = requests.post(API_URL, headers=headers, json=payload, timeout=15)
    return resp


def main():
    parser = argparse.ArgumentParser(description='HENNGECHALLENGE004)')
    parser.add_argument('-e', '--email', help='Your contact email (and HTTP Basic auth userid))', required=True)
    parser.add_argument('-g', '--gist', help='Your Gist URL (https://gist.github.com/USER/GIST_ID)', required=True)
    parser.add_argument('-l', '--language', help='solution language: pythonor golang ', default='python')
    args = parser.parse_args()
def main():
    try:
        print('Generating TOTP and submitting...')
        response = submit_solution()
    except Exception as exc:
        print('Error during submission:', exc)
        sys.exit(1)

    print('\n--- Response ---')
    print('Status code:', response.status_code)
    try:
        print('Body:', response.text)
    except Exception:
        print('Body: <unprintable>')

    if response.status_code == 200:
        print('\nSubmission successful!')
    else:
        print('\nSubmission failed. Check your email, gist URL, TOTP generation, and network connectivity.')


if __name__ == '__main__':
    main()






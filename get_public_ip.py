#!/usr/bin/env python3
"""Get public IP from multiple providers and persist to previous_ip.txt."""

import argparse
import ipaddress
import os
import random
import urllib.request
import urllib.error

SERVICES = [
    "https://api.ipify.org",
    "https://ifconfig.me/ip",
    "https://ident.me",
]

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
PREVIOUS_IP_FILE = os.path.join(SCRIPT_DIR, "previous_ip.txt")


def debug_log(msg, enabled=False):
    if enabled:
        print(f"[DEBUG] {msg}")


def fetch_ip(url, timeout=10, debug=False):
    debug_log(f"Fetching IP from provider: {url}", debug)
    req = urllib.request.Request(url, headers={"User-Agent": "HomeAssistant python-ip-check/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        text = resp.read().decode("utf-8", errors="ignore").strip()
        debug_log(f"Received response from {url}: {text!r}", debug)
        return text


def validate_ip(ip_str, debug=False):
    if not ip_str:
        debug_log("Empty IP string received", debug)
        return False

    try:
        ipaddress.ip_address(ip_str)
        debug_log(f"Validated IP address: {ip_str}", debug)
        return True
    except ValueError:
        debug_log(f"Invalid IP address format: {ip_str}", debug)
        return False


def read_previous_ip(debug=False):
    if not os.path.exists(PREVIOUS_IP_FILE):
        debug_log(f"Previous IP file not found; creating {PREVIOUS_IP_FILE} with empty value", debug)
        with open(PREVIOUS_IP_FILE, "w", encoding="utf-8") as f:
            f.write("")
        return ""

    with open(PREVIOUS_IP_FILE, "r", encoding="utf-8") as f:
        value = f.read().strip()
        debug_log(f"Read previous IP from file: {value!r}", debug)
        return value


def write_previous_ip(ip_str, debug=False):
    debug_log(f"Writing current IP to file: {ip_str}", debug)
    with open(PREVIOUS_IP_FILE, "w", encoding="utf-8") as f:
        f.write(ip_str)


def get_current_ip(debug=False):
    providers = SERVICES.copy()
    random.shuffle(providers)
    debug_log(f"Provider evaluation order: {providers}", debug)

    for url in providers:
        debug_log(f"Trying provider: {url}", debug)
        try:
            ip_text = fetch_ip(url, debug=debug)
        except Exception as exc:
            debug_log(f"Error fetching from {url}: {exc}", debug)
            continue

        if not ip_text:
            debug_log(f"Provider {url} returned empty response", debug)
            continue

        if not validate_ip(ip_text, debug=debug):
            debug_log(f"Provider {url} returned invalid IP; trying next provider", debug)
            continue

        debug_log(f"Valid IP found: {ip_text} (provider {url})", debug)
        return ip_text

    debug_log("All providers failed or returned invalid IP", debug)
    return None


def parse_args():
    parser = argparse.ArgumentParser(description="Retrieve public IP from multiple providers")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    return parser.parse_args()


def main():
    args = parse_args()
    debug = args.debug

    debug_log("Starting get_public_ip script", debug)
    ip = get_current_ip(debug=debug)

    if not ip:
        print("Failed to retrieve IP Address")
        return

    previous_ip = read_previous_ip(debug=debug)
    if ip != previous_ip:
        debug_log(f"IP changed from {previous_ip!r} to {ip!r}; updating file", debug)
        write_previous_ip(ip, debug=debug)
    else:
        debug_log("Retrieved IP is same as previous IP; no update needed, returning previous IP", debug)

    print(ip)


if __name__ == "__main__":
    main()

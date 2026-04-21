"""
Manual test script for the Mental Health Text Analyzer API.
Run this AFTER starting the server: python app.py

Usage:
    python test_api.py
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8000"


def test_predict_success():
    """Test a valid prediction request."""
    print("=" * 60)
    print("TEST 1: Valid prediction request")
    print("=" * 60)

    payload = {
        "text": (
            "I have been feeling extremely anxious lately. My heart races "
            "for no reason, I can't sleep, and I keep worrying about things "
            "that haven't happened yet. It feels like something bad is always "
            "about to happen."
        )
    }

    resp = requests.post(f"{BASE_URL}/predict", json=payload)
    print(f"Status: {resp.status_code}")

    if resp.status_code == 200:
        data = resp.json()
        print(f"Success: {data['success']}")
        print(f"Top Label: {data['top_label']}")
        print(f"Interpretation: {data.get('interpretation', 'N/A')}")
        print(f"Disclaimer: {data['disclaimer'][:60]}...")
        print("\nPredictions:")
        for p in data["predictions"]:
            bar = "█" * int(p["probability"] * 40)
            print(f"  {p['label']:>22s}  {p['probability']*100:5.1f}%  {bar}")
        print("\n✅ PASSED")
    else:
        print(f"❌ FAILED — {resp.text}")


def test_predict_empty():
    """Test that empty text is rejected."""
    print("\n" + "=" * 60)
    print("TEST 2: Empty text (should fail validation)")
    print("=" * 60)

    resp = requests.post(f"{BASE_URL}/predict", json={"text": ""})
    print(f"Status: {resp.status_code}")

    if resp.status_code == 422:
        print("✅ PASSED — Validation correctly rejected empty input.")
    else:
        print(f"❌ FAILED — Expected 422, got {resp.status_code}")


def test_predict_short():
    """Test that very short text is rejected."""
    print("\n" + "=" * 60)
    print("TEST 3: Short text (should fail validation)")
    print("=" * 60)

    resp = requests.post(f"{BASE_URL}/predict", json={"text": "Hi"})
    print(f"Status: {resp.status_code}")

    if resp.status_code == 422:
        print("✅ PASSED — Validation correctly rejected short input.")
    else:
        print(f"❌ FAILED — Expected 422, got {resp.status_code}")


def test_predict_casual():
    """Test casual/neutral text to check interpretation."""
    print("\n" + "=" * 60)
    print("TEST 4: Casual conversation text")
    print("=" * 60)

    payload = {
        "text": (
            "Hey! Just wanted to check in. I went grocery shopping today "
            "and tried a new recipe for dinner. The weather has been really "
            "nice lately. Hope you're doing well!"
        )
    }

    resp = requests.post(f"{BASE_URL}/predict", json=payload)
    print(f"Status: {resp.status_code}")

    if resp.status_code == 200:
        data = resp.json()
        print(f"Top Label: {data['top_label']}")
        print(f"Interpretation: {data.get('interpretation', 'N/A')}")
        print("\n✅ PASSED")
    else:
        print(f"❌ FAILED — {resp.text}")


if __name__ == "__main__":
    print("\n🧪 Mental Health Text Analyzer — API Test Suite\n")
    try:
        test_predict_success()
        test_predict_empty()
        test_predict_short()
        test_predict_casual()
        print("\n" + "=" * 60)
        print("All tests complete.")
        print("=" * 60)
    except requests.ConnectionError:
        print("❌ Could not connect to the server. Is it running on port 8000?")
        sys.exit(1)

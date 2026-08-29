import requests


PLAYER_ID = 1

URL = f"https://fantasy.premierleague.com/api/element-summary/{PLAYER_ID}/"


def main():
    print(f"Requesting player ID: {PLAYER_ID}")
    print(f"URL: {URL}")

    response = requests.get(URL, timeout=30)

    print("\nStatus code:", response.status_code)

    response.raise_for_status()

    data = response.json()

    # ----------------------------------------
    # Basic player information
    # ----------------------------------------

    print("\n===== PLAYER =====")

    if "history" in data:
        print(f"History rows: {len(data['history'])}")

    if "history_past" in data:
        print(f"Past-season rows: {len(data['history_past'])}")

    if "fixtures" in data:
        print(f"Upcoming fixtures: {len(data['fixtures'])}")

    # ----------------------------------------
    # Current-season history
    # ----------------------------------------

    if data["history"]:

        print("\n===== HISTORY FIELDS =====")
        print(sorted(data["history"][0].keys()))

        print("\n===== FIRST HISTORY ROW =====")
        print(data["history"][0])

    else:
        print("\nNo current-season history found.")

    # ----------------------------------------
    # Previous-season history
    # ----------------------------------------

    if data["history_past"]:

        print("\n===== PAST SEASON FIELDS =====")
        print(sorted(data["history_past"][0].keys()))

        print("\n===== FIRST PAST-SEASON ROW =====")
        print(data["history_past"][0])


if __name__ == "__main__":
    main()
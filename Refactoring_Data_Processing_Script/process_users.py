# OmniCore Systems - Ingestion Pipeline (v0.1-alpha)
# Author: Mohamed Salah (Data Engineering Intern)
# Note: Handles routing incoming user IDs to different ML dataset nodes.
import pandas as pd

print("Initializing OmniCore ML Data Ingestion...")

# Load incoming user IDs from the upstream pipeline CSV file.
user_list = pd.read_csv("Refactoring_Data_Processing_Script/user_ids-csv.csv")["user_id"].tolist()


def process_id(user_id):
    """
    Convert a user ID to an integer and route it to the
    appropriate ML node based on whether it is even or odd.

    Returns:
        True: If the ID is processed successfully.
        False: If the ID contains an invalid format.
    """
    try:
        # Convert the incoming user ID into an integer.
        id_as_number = int(user_id)

        # Use the modulus operator (% 2) to determine parity:
        # A remainder of 0 means the ID is even; otherwise, it is odd.
        is_user_id_even = id_as_number % 2

        if not is_user_id_even:
            # Processing logic for even IDs (ML Node A).
            print("Processing Even ID")
            print("Establishing secure connection to ML Node A...")
            print("Validating user metrics...")
            print(f"Saving user ID {id_as_number} to Node A.")
            print("========================================")

            return True

        else:
            # Processing logic for odd IDs (ML Node B).
            print("Processing Odd ID")
            print("Establishing secure connection to ML Node B...")
            print("Validating user metrics...")
            print(f"Saving user ID {id_as_number} to Node B.")
            print("========================================")

            return True

    except ValueError:
        # Handle invalid IDs gracefully instead of crashing the pipeline.
        print("Invalid ID Format")
        return False


# Iterate through the incoming user IDs and process each item.
for current_id in user_list:

    # Display the current ID before attempting to process it.
    # Use ANSI escape codes to highlight the ID in bold for better visibility"\033[1m{current_id}\033[0m".
    print(f"Fetching user ID \033[1m{current_id}\033[0m from the stream...")

    # Stop processing immediately when the STOP keyword is encountered.
    if current_id == "STOP":
        print("STOP keyword found. Shutting down pipeline.")
        print("========================================")
        break
    # Check if the current_id is valid before processing
    if process_id(current_id) is False:
         print(f"Skipping invalid ID: {current_id}")
         print("========================================")
         continue

print("OmniCore ingestion pipeline finished processing the batch.")
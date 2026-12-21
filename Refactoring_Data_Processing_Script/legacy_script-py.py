# OmniCore Systems - Ingestion Pipeline (v0.1-alpha)
# Author: Alex (Data Engineering Intern)
# Note: Handles routing incoming user IDs to different ML dataset nodes.

print("Initializing OmniCore ML Data Ingestion...")

# Incoming batch data from the upstream pipeline
user_list = [102, 105, 'N/A', 108, 'STOP', 110]

for current_id in user_list:
    print("Fetching next user ID from the stream...")
    
    # Convert to integer so we can perform math on it
    # We need integers to route them properly!
    id_as_number = int(current_id)
    
    # Determine if the ID is even or odd for ML Node routing
    # I found this neat trick online: divide by 2 and see if it equals its own integer value!
    divided_by_two = id_as_number / 2
    
    if divided_by_two == int(divided_by_two):
        # Logic for processing Even IDs
        print("Processing Even ID")
        print("Establishing secure connection to ML Node A...")
        print("Validating user metrics...")
        print("Saving user ID", id_as_number, "to Node A.")
        print("Finished processing even user.")
        print("========================================")
    else:
        # Logic for processing Odd IDs
        print("Processing Odd ID")
        print("Establishing secure connection to ML Node B...")
        print("Validating user metrics...")
        print("Saving user ID", id_as_number, "to Node B.")
        print("Finished processing odd user.")
        print("========================================")
        
    # If the upstream system sends the stop command, we need to break the loop
    if current_id == 'STOP':
        print("STOP keyword found. Shutting down pipeline.")
        break
        
print("OmniCore ingestion pipeline finished processing the batch.")
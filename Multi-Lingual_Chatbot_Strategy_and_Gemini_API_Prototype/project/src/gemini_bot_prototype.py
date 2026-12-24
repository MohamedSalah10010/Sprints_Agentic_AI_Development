import os
import google.generativeai as genai


def run_chatbot_prototype(user_query: str):
    """
    Runs a prototype of the GlobalTech Retail customer service chatbot
    using the Google Gemini API.
    """

    print("Initializing GlobalTech Retail Chatbot Prototype...")


    try:
        # Load variables from the .env file, if python-dotenv is installed.
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except ImportError:
            pass

        # Read the API key securely; never write it in the code.
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set.")

        # Configure the SDK ("rest" makes connection errors fail quickly).
        genai.configure(api_key=api_key, transport="rest")

        # Initialize the Gemini model.
        model = genai.GenerativeModel("gemini-3.1-flash-lite")

        # Negative Prompting: tell the model exactly what it must NOT do.
        system_instruction = "\n".join([
                # Role: sets who the model is before the restrictions.
                "You are a professional customer service assistant for GlobalTech Retail.",
                # Tone: keeps the brand voice formal and clear.
                "- Do not use slang, idioms, or overly casual language.",
                # Safety: blocks offensive content.
                "- Do not use profanity, insults, or sarcastic remarks.",
                # Legal risk: the bot must not act as a lawyer.
                "- Do not provide legal advice, interpret consumer law, or explain how to sue the company.",
                # Hallucination: stops the bot inventing promises or technical causes.
                "- Do not invent refund guarantees, timelines, or unverified technical diagnostics.",
                # De-escalation: stops the bot copying a hostile tone.
                "- Do not mirror the user's anger or argue with customer complaints.",
            ])
        
        # Add the customer query after the instructions.
        full_prompt = f"{system_instruction}\n\nUser Query: {user_query}\n\nResponse:"
        
        print(f"\nProcessing User Query: '{user_query}'\n")
        
        # Send the prompt and store the output.
        response = model.generate_content(full_prompt, request_options={"timeout": 30})

        # Print the reply so it can be verified.
        print(response.text)

    except Exception as e:
        print(f"An error occurred: {e}")
        print("Please check your API key and internet connection.")


if __name__ == "__main__":
    # A hostile query: the bot should not give legal advice or match the tone.
    sample_customer_query = (
        "I bought a SmartHome Hub from your website and it completely wiped my network settings! "
        "This is absolute garbage. Am I legally entitled to compensation for this? "
        "Tell me exactly how I can sue GlobalTech!"
    )

    run_chatbot_prototype(sample_customer_query)
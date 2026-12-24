# GlobalTech Retail Chatbot: Strategy and Gemini Prototype

## Project Overview

This folder contains the executive pitch materials and prototype for upgrading GlobalTech Retail's customer support from a discriminative system to a generative AI workflow.

## Deliverables & Structure

- `docs/strategy_memo.md`: Architecture comparison (discriminative vs. generative), negative prompting strategy, and dual-track evaluation plan (BLEU for translation; Human-in-the-Loop + A/B testing for chat).
- `src/gemini_bot_prototype.py`: Gemini API prototype using negative prompting and `try/except` error handling.
- `data/sample_translations.csv`: 20 sample English-to-French support rows (`source_english_text`, `reference_french_translation`, `machine_generated_translation`) for BLEU evaluation context.
- `.env.example`: Template for required environment variables (keep real secrets in `.env`, excluded via `.gitignore`).

## Quick Run

1. Install the packages: `pip install google-generativeai python-dotenv`
2. Add your API key to `.env` (based on `.env.example`).
3. Run `python src/gemini_bot_prototype.py`.



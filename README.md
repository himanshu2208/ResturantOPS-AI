# RestaurantOps AI (in progress)

A restaurant assistant built with Python and the Gemini API.

## Working
- RAG over restaurant information (embeddings + cosine similarity)
- Gemini function calling: availability check and reservation creation
- Pydantic validation and SQLite storage

## Planned
- pytest evaluation suite, human handoff, FastAPI endpoints

## Run
pip install google-genai python-dotenv pydantic
Put GEMINI_API_KEY=your_key in a .env file
python rag.py
python main.py

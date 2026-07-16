import os
import sys
from llama_index.core import VectorStoreIndex, StorageContext, load_index_from_storage, Settings
# UPDATED IMPORTS (Fixes Deprecation Warnings)
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.readers.json import JSONReader

# --- CONFIGURATION ---
# ⚠️ WARNING: Revoke this key after testing.
TEST_API_KEY = "AIzaSyDEFeVBK79O_cC_StrowVPrgd5RADxq_4Q"
DATA_FILE = "Forensic_Evidence_for_analysis.json"
PERSIST_DIR = "./storage"  # Folder where we will save the "brain"

# --- 1. SETUP MODELS (New Syntax) ---
# We use GoogleGenAI instead of Gemini
Settings.llm = GoogleGenAI(
    model="models/gemini-2.5-flash", 
    api_key=TEST_API_KEY
)

# Fix for 429 Error: embed_batch_size=10
# This slows down the upload so you don't hit the Free Tier limit.
Settings.embed_model = GoogleGenAIEmbedding(
    model_name="models/gemini-embedding-001", 
    api_key=TEST_API_KEY,
    embed_batch_size=10 
)

def main():
    index = None

    # --- 2. CHECK FOR SAVED INDEX ---
    # If we have already processed the file, load it from disk (Saves API Quota)
    if os.path.exists(PERSIST_DIR):
        print(f"Loading saved index from {PERSIST_DIR}...")
        storage_context = StorageContext.from_defaults(persist_dir=PERSIST_DIR)
        index = load_index_from_storage(storage_context)
    else:
        # --- 3. CREATE NEW INDEX (Only runs once) ---
        print(f"Index not found. Processing {DATA_FILE} for the first time...")
        
        reader = JSONReader(levels_back=0)
        try:
            documents = reader.load_data(input_file=DATA_FILE)
        except FileNotFoundError:
            print(f"Error: Could not find '{DATA_FILE}'.")
            return

        print("Indexing data (this may take a moment)...")
        index = VectorStoreIndex.from_documents(documents)
        
        # Save to disk so we don't have to do this again
        print(f"Saving index to {PERSIST_DIR}...")
        index.storage_context.persist(persist_dir=PERSIST_DIR)

    # --- 4. CHAT ENGINE ---
    chat_engine = index.as_chat_engine(
        chat_mode="context", 
        system_prompt="You are a forensic analyst assistant. Answer strictly based on the provided JSON context."
    )

    # --- 5. INTERACTIVE LOOP ---
    print("\n" + "="*40)
    print(" FORENSIC AI ANALYST READY")
    print(" Type 'exit' to stop.")
    print("="*40 + "\n")

    while True:
        try:
            user_input = input("You: ")
            if user_input.lower() in ['exit', 'quit', 'q']:
                break
            if not user_input.strip():
                continue

            response = chat_engine.stream_chat(user_input)
            
            print("AI: ", end="")
            for token in response.response_gen:
                print(token, end="", flush=True)
            print("\n" + "-"*20)

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"\nError: {e}")

if __name__ == "__main__":
    main()
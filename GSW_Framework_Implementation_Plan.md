# 🚀 GSW Framework Implementation Plan

Here is a step-by-step plan to proceed, from prototyping your prompts to building a functional Generative Semantic Workspace (GSW) framework.

---

## 🧪 Step 1: Set Up & Prototype the Operator (in CLI)

Your first goal is to perfect the **Operator** prompt. The CLI is the fastest way to do this.

1.  **Get Your Tools:**
    * Install the Gemini CLI.
    * Create a new project folder.
    * Find a test document. Don't use a whole book. A 5-10 paragraph news story or a short story is perfect. Save it as `test_story.txt`.

2.  **Isolate Your First Chunk:**
    * Copy *only the first paragraph* of your story.

3.  **Prototype in CLI:**
    * Go to your terminal.
    * Use the **Operator Prompt** (the markdown file you just saved) with your first paragraph. The command will look something like this:
        ```bash
        gemini --prompt-file operator_prompt.md "Input Text: [Paste your first paragraph here]"
        ```
    * **Analyze the Output:** Look at the JSON. Did it correctly identify the actors? Are the "roles" and "states" accurate? Are the "forward-falling questions" logical?

4.  **Iterate and "Guide":**
    * The output probably *won't* be perfect the first time.
    * **Edit** your `operator_prompt.md` file. Maybe you need to be more specific about what a "state" is or how to format "actors".
    * Run the CLI command again with the *same paragraph* and the *updated prompt*.
    * Repeat this "guide, test, tweak" loop until you get a high-quality JSON output every time.

---

## 🔄 Step 2: Prototype the Reconciler (in CLI)

Now you need to teach the AI how to *merge* the JSON maps.

1.  **Generate Operator Maps:**
    * Run your perfected **Operator** prompt (from Step 1) on 2-3 *different* paragraphs from your `test_story.txt`.
    * Save the JSON outputs (e.g., `chunk1.json`, `chunk2.json`, `chunk3.json`).

2.  **Create Your Reconciler Prompt:**
    * Create a new file: `reconciler_prompt.md`.
    * This prompt needs to instruct the AI to perform the merge logic. Its instructions will be something like:
        > "You will receive a JSON list of 'semantic maps.' Your task is to merge these into one 'Global Semantic Workspace.'
        > 1.  Identify actors with the same 'name' across all maps and merge them.
        > 2.  Create a chronological timeline of 'states' for each actor.
        > 3.  Look at the 'forward_falling_questions' from early maps.
        > 4.  Use information from later maps to provide 'answers' to those questions."

3.  **Test the Reconciler:**
    * In your terminal, feed the *contents* of your 2-3 JSON files to this new prompt:
        ```bash
        gemini --prompt-file reconciler_prompt.md "[Paste JSON from chunk1, chunk2, and chunk3 here]"
        ```
    * **Analyze the Output:** Look at the new, single JSON. Did it correctly merge the actors? Did it answer the questions from `chunk1.json` using info from `chunk3.json`?

4.  **Iterate:** Tweak the `reconciler_prompt.md` file until it successfully merges your test chunks into a coherent "workspace."

---

## 🤖 Step 3: Automate the Pipeline (Python + API)

You've "guided" the model. Now, you build the "working model" by replacing the manual CLI work with code.

1.  **Set Up Your Script:**
    * Create a Python script (e.g., `build_workspace.py`).
    * Install the Gemini API client library (`pip install google-generativeai`).

2.  **Write the Pipeline Code:** Your script will do the following:
    ```python
    import google.generativeai as genai
    import json
    
    # 1. Configure your API key
    genai.configure(api_key="YOUR_API_KEY")
    
    # 2. Load your perfected prompts from the files
    with open('operator_prompt.md', 'r') as f:
        operator_prompt = f.read()
    with open('reconciler_prompt.md', 'r') as f:
        reconciler_prompt = f.read()
    
    # 3. Load and chunk your story
    with open('test_story.txt', 'r') as f:
        full_story = f.read()
    text_chunks = full_story.split("\n\n") # Split by paragraph
    
    operator_maps = []
    model = genai.GenerativeModel('gemini-pro') # Or your model of choice
    
    # 4. STEP 1: Run the OPERATOR loop
    print("Processing chunks with Operator...")
    for chunk in text_chunks:
        response = model.generate_content(operator_prompt + " Input Text: " + chunk)
        # Add error handling here!
        operator_maps.append(response.text) # Or response.json() if available
    
    # 5. STEP 2: Run the RECONCILER once
    print("Merging maps with Reconciler...")
    reconciler_input = json.dumps(operator_maps)
    final_workspace = model.generate_content(reconciler_prompt + " " + reconciler_input)
    
    # 6. Save your Global Semantic Workspace!
    with open('global_workspace.json', 'w') as f:
        f.write(final_workspace.text)
        
    print("Global Workspace created! Saved to global_workspace.json")
    ```

---

## 🔍 Step 4: Build the QA Agent

This is the final step from the paper: using your `global_workspace.json` to answer questions.

1.  **Create Your QA Prompts:**
    * Create `entity_summary_prompt.md`. This prompt will take an actor's data from your JSON and turn it into a natural-language summary.
    * Create `final_qa_prompt.md`. This prompt will take the user's question *and* the summaries to produce the final answer.

2.  **Create Your Query Script:**
    * Write a new script (e.g., `ask.py`).
    * This script will:
        1.  Take a user's question (e.g., `"What locations did Carter Stewart visit?"`).
        2.  Load the `global_workspace.json`.
        3.  Find the relevant actors in the JSON (e.g., "Carter Stewart").
        4.  **Call the Gemini API** with `entity_summary_prompt.md` to generate summaries for those actors.
        5.  **Call the Gemini API** *again* with `final_qa_prompt.md`, giving it the user's question and the summaries you just generated.
        6.  Print the final answer to the user.

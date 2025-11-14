import google.generativeai as genai
import json
import sys

# --- CONFIGURATION ---
API_KEY = "AIzaSyAVvv1EgCZU56Jf98EsyFBqul4e_jpaXG4" # <-- PUT YOUR API KEY HERE
WORKSPACE_FILE = "global_workspace.json"
ENTITY_SUMMARY_PROMPT_FILE = "entity_summary_prompt.md"
FINAL_QA_PROMPT_FILE = "final_qa_prompt.md"
# ---------------------

def load_json(filepath):
    """Loads the Global Workspace JSON file."""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: {filepath} not found.")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: {filepath} is not valid JSON.")
        sys.exit(1)

def load_prompt(filepath):
    """Loads a prompt file from disk."""
    try:
        with open(filepath, 'r') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: {filepath} not found.")
        sys.exit(1)

def find_relevant_actors(workspace, question):
    """
    Finds relevant actor data from the workspace based on the question.
    This is a simple string-matching implementation.
    """
    relevant_actors = []
    question_lower = question.lower()
    
    # Check actors
    for actor in workspace.get("actors", []):
        if actor["name"].lower() in question_lower:
            relevant_actors.append(actor)
            
    # If no matches, check the narrative summary (fallback)
    if not relevant_actors:
        narrative_summary = workspace.get("narrative_summary", "").lower()
        if question_lower in narrative_summary:
            # If the question is about the general narrative, return all actors
            return workspace.get("actors", [])
            
    # Simple implementation: just return the first match if any
    # A better implementation would find all matches.
    if relevant_actors:
        return relevant_actors
    else:
        # If no specific actor is found, return the narrative summary itself
        # as a fallback "actor" for the summarizer.
        return [{"name": "Narrative Summary", "summary": workspace.get("narrative_summary", "")}]


def get_summaries(model, summary_prompt, actor_data_list):
    """Generates entity summaries using the LLM."""
    summaries = []
    for actor_data in actor_data_list:
        # Format the input for the summary prompt
        prompt_input = f"actor_data: {json.dumps(actor_data)}"
        
        try:
            response = model.generate_content(summary_prompt + "\n" + prompt_input)
            summaries.append(response.text)
        except Exception as e:
            print(f"Error generating summary for {actor_data.get('name')}: {e}")
            summaries.append(f"Summary for {actor_data.get('name')} could not be generated.")
            
    return "\n".join(summaries)

def get_final_answer(model, qa_prompt, question, summaries):
    """Generates the final answer using the LLM."""
    # Format the input for the final QA prompt
    prompt_input = f"Question: {question}\n\nKnowledge Base Information:\n{summaries}"
    
    try:
        response = model.generate_content(qa_prompt + "\n" + prompt_input)
        return response.text
    except Exception as e:
        return f"Error generating final answer: {e}"

def main():
    # 1. Get the user's question
    if len(sys.argv) > 1:
        user_question = " ".join(sys.argv[1:])
    else:
        user_question = input("Ask a question about the story: ")
        
    if not user_question:
        print("No question provided.")
        return

    # 2. Configure the API
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel('gemini-2.5-pro')

    # 3. Load all necessary files
    print("Loading workspace and prompts...")
    workspace = load_json(WORKSPACE_FILE)
    summary_prompt = load_prompt(ENTITY_SUMMARY_PROMPT_FILE)
    qa_prompt = load_prompt(FINAL_QA_PROMPT_FILE)

    # 4. Find relevant info
    print("Finding relevant entities...")
    relevant_actors = find_relevant_actors(workspace, user_question)
    
    if not relevant_actors:
        print("Sorry, I couldn't find any information relevant to your question.")
        return

    # 5. Generate Summaries
    print("Generating summaries...")
    knowledge_base = get_summaries(model, summary_prompt, relevant_actors)
    
    # 6. Get Final Answer
    print("Generating final answer...")
    final_answer = get_final_answer(model, qa_prompt, user_question, knowledge_base)
    
    # 7. Print the answer
    print("\n--- Answer ---")
    print(final_answer)

if __name__ == "__main__":
    main()

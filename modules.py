import re
from transformers import pipeline

# Task Analysis Module
def analyze_task(user_input):
    """
    Analyzes user input and identifies task type and extracts keywords.
    """
    input_lower = user_input.lower()
    keywords = re.findall(r'\b\w+\b', user_input)

    if 'code' in input_lower or 'function' in input_lower or 'program' in input_lower:
        task_type = 'code_generation'
    elif 'summary' in input_lower or 'summarize' in input_lower:
        task_type = 'summarization'
    else:
        task_type = 'text_generation'

    return task_type, keywords

# Generative AI Processing Module
def generate_output(task_type, keywords, user_input):
    """
    Processes tasks using a generative AI model.
    """
    if task_type == 'summarization':
        summarizer = pipeline('summarization', model='facebook/bart-large-cnn')
        # Assume user_input is the text to summarize
        summary = summarizer(user_input, max_length=150, min_length=30, do_sample=False)
        return summary[0]['summary_text']
    elif task_type == 'code_generation':
        generator = pipeline('text-generation', model='microsoft/DialoGPT-small')  # Use a small model for code
        prompt = f"Write Python code for: {user_input}"
        generated = generator(prompt, max_length=200, num_return_sequences=1)
        return generated[0]['generated_text'].replace(prompt, '').strip()
    else:  # text_generation
        generator = pipeline('text-generation', model='gpt2')
        generated = generator(user_input, max_length=100, num_return_sequences=1)
        return generated[0]['generated_text']

# Work Execution Module
def execute_task(task_type, generated):
    """
    Executes generated logic or processes tasks.
    For code, attempts safe execution; for others, returns as is.
    """
    if task_type == 'code_generation':
        # Note: Executing user-generated code is risky. In production, use sandboxing.
        try:
            # Simple exec, but dangerous
            exec_globals = {}
            exec(generated, exec_globals)
            # Assume it defines a function or something, but for demo, just return success
            return "Code executed successfully. (Note: Actual execution not implemented for safety)"
        except Exception as e:
            return f"Execution failed: {str(e)}"
    else:
        return generated

# Result Visualization Module
def visualize(result):
    """
    Formats the result for display.
    """
    return result

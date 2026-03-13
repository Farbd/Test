import csv
import os
import sys
from typing import List, Dict
import openai
from openai import OpenAI

def read_csv_file(filename: str) -> List[Dict[str, str]]:
    """Read CSV file and return list of dictionaries."""
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Error: {filename} not found in the current directory.")
    
    rows = []
    with open(filename, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            rows.append(row)
    
    return rows

def get_user_inputs():
    """Get prompt and batch size from user."""
    prompt = input("Enter the prompt P: ").strip()
    if not prompt:
        raise ValueError("Prompt cannot be empty.")
    
    while True:
        try:
            n = int(input("Enter the batch size N: ").strip())
            if n <= 0:
                print("Batch size must be a positive integer. Please try again.")
                continue
            return prompt, n
        except ValueError:
            print("Invalid input. Please enter a valid integer for batch size.")

def process_row_with_llm(client: OpenAI, prompt: str, row: Dict[str, str]) -> str:
    """Process a single row with the LLM using the prompt."""
    # Format the prompt with row data
    # Replace {column_name} placeholders if they exist, or append row data
    formatted_prompt = prompt
    
    # If prompt contains placeholders like {column_name}, replace them
    # Otherwise, append the row data to the prompt
    if '{' in prompt and '}' in prompt:
        # Try to replace placeholders
        try:
            formatted_prompt = prompt.format(**row)
        except KeyError:
            # If placeholder doesn't exist, append row data
            row_data = ", ".join([f"{k}: {v}" for k, v in row.items()])
            formatted_prompt = f"{prompt}\n\nRow data: {row_data}"
    else:
        # Append row data to the prompt
        row_data = ", ".join([f"{k}: {v}" for k, v in row.items()])
        formatted_prompt = f"{prompt}\n\nRow data: {row_data}"
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "user", "content": formatted_prompt}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error: {str(e)}"

def process_batch(client: OpenAI, prompt: str, batch: List[Dict[str, str]]) -> List[str]:
    """Process a batch of rows with the LLM."""
    results = []
    for i, row in enumerate(batch):
        print(f"Processing row {i + 1}/{len(batch)} in current batch...")
        result = process_row_with_llm(client, prompt, row)
        results.append(result)
    return results

def write_output_csv(filename: str, input_rows: List[Dict[str, str]], responses: List[str], fieldnames: List[str]):
    """Write output CSV with original data plus LLM responses."""
    with open(filename, 'w', newline='', encoding='utf-8') as file:
        # Add 'LLM_Response' column
        output_fieldnames = fieldnames + ['LLM_Response']
        writer = csv.DictWriter(file, fieldnames=output_fieldnames)
        writer.writeheader()
        
        for row, response in zip(input_rows, responses):
            output_row = row.copy()
            output_row['LLM_Response'] = response
            writer.writerow(output_row)

def load_api_key(filename: str = "api_key.txt") -> str:
    """Load OpenAI API key from file."""
    if not os.path.exists(filename):
        print(f"Error: {filename} not found in the current directory.")
        print(f"Please create {filename} and add your OpenAI API key on the first line.")
        sys.exit(1)
    
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            api_key = file.read().strip()
            if not api_key:
                print(f"Error: {filename} is empty. Please add your OpenAI API key.")
                sys.exit(1)
            return api_key
    except Exception as e:
        print(f"Error reading {filename}: {str(e)}")
        sys.exit(1)

def main():
    """Main function to orchestrate the batch LLM processing."""
    input_filename = "LLMInput.csv"
    output_filename = "LLMOutput.csv"
    
    # Load OpenAI API key from file
    api_key = load_api_key()
    
    # Initialize OpenAI client
    client = OpenAI(api_key=api_key)
    
    try:
        # Read input CSV
        print(f"Reading {input_filename}...")
        rows = read_csv_file(input_filename)
        print(f"Found {len(rows)} rows in {input_filename}")
        
        if len(rows) == 0:
            print("Error: CSV file is empty.")
            sys.exit(1)
        
        # Get fieldnames from first row
        fieldnames = list(rows[0].keys())
        
        # Get user inputs
        prompt, batch_size = get_user_inputs()
        print(f"\nProcessing {len(rows)} rows in batches of {batch_size}...")
        
        # Process rows in batches
        all_responses = []
        total_batches = (len(rows) + batch_size - 1) // batch_size  # Ceiling division
        
        for batch_num in range(total_batches):
            start_idx = batch_num * batch_size
            end_idx = min(start_idx + batch_size, len(rows))
            batch = rows[start_idx:end_idx]
            
            print(f"\nProcessing batch {batch_num + 1}/{total_batches} (rows {start_idx + 1} to {end_idx})...")
            batch_responses = process_batch(client, prompt, batch)
            all_responses.extend(batch_responses)
        
        # Write output CSV
        print(f"\nWriting results to {output_filename}...")
        write_output_csv(output_filename, rows, all_responses, fieldnames)
        
        print(f"\n✓ Successfully processed {len(rows)} rows!")
        print(f"✓ Output saved to {output_filename}")
        
    except FileNotFoundError as e:
        print(e)
        sys.exit(1)
    except ValueError as e:
        print(e)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nProcess interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()

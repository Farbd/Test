# Batch LLM Analysis Application

This application processes CSV files by sending each row to OpenAI's LLM API with a custom prompt.

## Features

- Reads `LLMInput.csv` from the current directory
- Prompts user for a custom prompt and batch size
- Processes rows in batches to optimize API usage
- Saves results to `LLMOutput.csv` with original data plus LLM responses

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Add your OpenAI API key to `api_key.txt`:
   - Open `api_key.txt` in a text editor
   - Replace `your-openai-api-key-here` with your actual OpenAI API key
   - Save the file
   
   **Note:** The `api_key.txt` file is in `.gitignore` to prevent accidentally committing your API key.

## Usage

1. Place your input CSV file as `LLMInput.csv` in the same directory as the script
2. Run the application:
```bash
python batch_llm_processor.py
```
3. Enter your prompt when prompted
4. Enter the batch size (number of rows to process at a time)
5. Wait for processing to complete
6. Find results in `LLMOutput.csv`

## How It Works

- The application reads all rows from `LLMInput.csv`
- It splits the rows into batches of size N (as specified by the user)
- For each row in each batch, it sends the prompt to OpenAI LLM
- The prompt can reference CSV columns using `{column_name}` syntax, or row data will be appended automatically
- Results are saved to `LLMOutput.csv` with an additional `LLM_Response` column

## Example

If your `LLMInput.csv` has:
```csv
Name,Age,City
John,25,New York
Jane,30,London
```

And you enter prompt: "Summarize this person: {Name}, {Age} years old, from {City}"
The LLM will process each row with the formatted prompt.

## Notes

- The application uses `gpt-4o-mini` model by default (can be changed in the code)
- Progress is displayed during processing
- Errors are captured and displayed in the output CSV if API calls fail

# Work-Assistant

AI-Powered Task Management Application with Email-to-Task Conversion

## Features

- **Task Management**: Create, organize, and track your tasks with priorities and due dates
- **AI Email-to-Task Converter**: Paste emails and let AI automatically extract actionable tasks
- **Dark Theme**: Modern, easy-on-the-eyes interface
- **Local Storage**: All data stored locally on your machine
- **Priority System**: High, Medium, Low priority tasks with color coding

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone this repository:
```bash
git clone https://github.com/Jwood1126-coder/Work-Assistant.git
cd Work-Assistant
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Download an AI model (GGUF format):
   - Visit [Hugging Face](https://huggingface.co/models?library=gguf)
   - Download a small model like `Llama-2-7B-Chat-GGUF` or similar
   - Note the path to the downloaded `.gguf` file

## Usage

### Running the Application

```bash
python work_assistant.py
```

### First-Time Setup

1. Open the application
2. Go to the **Settings** tab
3. Click **Browse...** and select your downloaded GGUF model file
4. Click **Save Settings**

### Using the AI Email-to-Task Converter

1. Go to the **📧 Email → Tasks** tab
2. Paste an email into the text area
3. Click **🤖 Extract Tasks**
4. Wait for AI to analyze the email and extract tasks
5. Review the extracted tasks
6. Click **➕ Add These Tasks to My List** to add them to your task list
7. Switch to the **📋 Tasks** tab to see your new tasks

### Managing Tasks

- **Add Task**: Type in the task field and click **➕ Add Task**
- **Set Priority**: Choose Low, Medium, or High priority
- **Complete Task**: Check the checkbox next to a task
- **Delete Task**: Click the 🗑️ button

## Example Email

```
Hi John,

Can you please review the Q4 report by Friday and send me your feedback?
Also, don't forget to schedule the team meeting for next week.

Thanks!
```

The AI will extract:
- Task: Review Q4 report (Due: Friday, Priority: High)
- Task: Schedule team meeting (Due: Next week, Priority: Medium)

## Data Storage

All data is stored locally in `~/.work_assistant/`:
- `todos.json`: Your task list
- `settings.json`: Application settings (model path, etc.)

## Troubleshooting

### llama-cpp-python Installation Issues

If you encounter issues installing `llama-cpp-python`, try:

```bash
# For CPU-only (recommended for beginners)
pip install llama-cpp-python

# For GPU support (requires CUDA)
CMAKE_ARGS="-DLLAMA_CUBLAS=on" pip install llama-cpp-python
```

### Model Not Found

Make sure:
1. You've downloaded a GGUF format model
2. The path in Settings points to the correct `.gguf` file
3. The file has read permissions

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - See LICENSE file for details

## Support

For issues and feature requests, please use the GitHub Issues page.
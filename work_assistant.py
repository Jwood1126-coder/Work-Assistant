#!/usr/bin/env python3
"""
Work Assistant - AI-Powered Task Management Application
Features: Task management, AI email-to-task conversion, and more
"""

import sys
import os
import json
from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QLineEdit, QComboBox, QDateEdit,
    QTableWidget, QTableWidgetItem, QTabWidget, QMessageBox, QFileDialog,
    QCheckBox, QHeaderView
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QDate
from PyQt6.QtGui import QFont

# Try to import llama-cpp-python for AI functionality
try:
    from llama_cpp import Llama
    LLAMA_AVAILABLE = True
except ImportError:
    LLAMA_AVAILABLE = False


class AIWorker(QThread):
    """Background worker for AI inference"""
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, model_path, prompt, max_tokens=500):
        super().__init__()
        self.model_path = model_path
        self.prompt = prompt
        self.max_tokens = max_tokens

    def run(self):
        try:
            if not LLAMA_AVAILABLE:
                self.error.emit("llama-cpp-python is not installed. Please install it first.")
                return

            # Load model and generate response
            llm = Llama(model_path=self.model_path, n_ctx=2048)
            response = llm(
                self.prompt,
                max_tokens=self.max_tokens,
                temperature=0.7,
                top_p=0.9,
            )

            output_text = response['choices'][0]['text']
            self.finished.emit(output_text)

        except Exception as e:
            self.error.emit(str(e))


class WorkAssistant(QMainWindow):
    """Main application window"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Work Assistant - AI Task Manager")
        self.setGeometry(100, 100, 1000, 700)

        # Data file paths
        self.data_dir = Path.home() / ".work_assistant"
        self.data_dir.mkdir(exist_ok=True)
        self.todos_file = self.data_dir / "todos.json"
        self.settings_file = self.data_dir / "settings.json"

        # Load settings
        self.settings = self.load_settings()
        self.current_model_path = self.settings.get("model_path", "")

        # Setup UI
        self.init_ui()
        self.load_todos_display()

    def init_ui(self):
        """Initialize the user interface"""
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Create tab widget
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # Setup tabs
        self.setup_tasks_tab()
        self.setup_ai_tab()
        self.setup_settings_tab()

        # Apply dark theme
        self.apply_dark_theme()

    def setup_tasks_tab(self):
        """Setup the main tasks management tab"""
        tasks_widget = QWidget()
        layout = QVBoxLayout(tasks_widget)

        # Title
        title = QLabel("📋 My Tasks")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        layout.addWidget(title)

        # Add task section
        add_layout = QHBoxLayout()

        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Enter a new task...")
        add_layout.addWidget(self.task_input)

        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["Low", "Medium", "High"])
        self.priority_combo.setCurrentText("Medium")
        add_layout.addWidget(self.priority_combo)

        btn_add = QPushButton("➕ Add Task")
        btn_add.clicked.connect(self.add_task)
        add_layout.addWidget(btn_add)

        layout.addLayout(add_layout)

        # Tasks table
        self.tasks_table = QTableWidget()
        self.tasks_table.setColumnCount(5)
        self.tasks_table.setHorizontalHeaderLabels(["✓", "Task", "Priority", "Due Date", "Actions"])
        self.tasks_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tasks_table)

        self.tabs.addTab(tasks_widget, "📋 Tasks")

    def setup_ai_tab(self):
        """Setup AI Email-to-Task Converter tab"""
        ai_widget = QWidget()
        layout = QVBoxLayout(ai_widget)

        title = QLabel("AI Email-to-Task Converter")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        layout.addWidget(title)

        instructions = QLabel("Paste an email below and AI will extract actionable tasks.")
        instructions.setStyleSheet("color: #ce9178; padding: 5px;")
        layout.addWidget(instructions)

        # Input section
        input_label = QLabel("Email Content:")
        input_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        layout.addWidget(input_label)

        self.ai_input = QTextEdit()
        self.ai_input.setPlaceholderText("Paste email content here...\n\nExample:\nHi John,\nCan you please review the Q4 report by Friday and send me your feedback?\nAlso, don't forget to schedule the team meeting for next week.\nThanks!")
        layout.addWidget(self.ai_input)

        # Action buttons
        btn_layout = QHBoxLayout()

        btn_extract = QPushButton("🤖 Extract Tasks")
        btn_extract.clicked.connect(self.extract_tasks_from_email)
        btn_layout.addWidget(btn_extract)

        btn_clear = QPushButton("Clear")
        btn_clear.clicked.connect(self.ai_input.clear)
        btn_layout.addWidget(btn_clear)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # Output section
        output_label = QLabel("Extracted Tasks:")
        output_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        layout.addWidget(output_label)

        self.ai_output = QTextEdit()
        self.ai_output.setReadOnly(True)
        self.ai_output.setPlaceholderText("Tasks will appear here...")
        layout.addWidget(self.ai_output)

        # Add tasks button
        btn_add_tasks = QPushButton("➕ Add These Tasks to My List")
        btn_add_tasks.clicked.connect(self.add_extracted_tasks)
        layout.addWidget(btn_add_tasks)

        self.tabs.addTab(ai_widget, "📧 Email → Tasks")

    def setup_settings_tab(self):
        """Setup settings tab"""
        settings_widget = QWidget()
        layout = QVBoxLayout(settings_widget)

        title = QLabel("⚙️ Settings")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        layout.addWidget(title)

        # AI Model Configuration
        model_label = QLabel("AI Model Path:")
        model_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        layout.addWidget(model_label)

        model_layout = QHBoxLayout()

        self.model_path_input = QLineEdit()
        self.model_path_input.setText(self.current_model_path)
        self.model_path_input.setPlaceholderText("Select a GGUF model file...")
        model_layout.addWidget(self.model_path_input)

        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self.browse_model)
        model_layout.addWidget(btn_browse)

        layout.addLayout(model_layout)

        # Save button
        btn_save = QPushButton("💾 Save Settings")
        btn_save.clicked.connect(self.save_settings)
        layout.addWidget(btn_save)

        # Status
        if LLAMA_AVAILABLE:
            status_text = "✅ llama-cpp-python is installed"
        else:
            status_text = "❌ llama-cpp-python is not installed\n\nInstall it with: pip install llama-cpp-python"

        status_label = QLabel(status_text)
        status_label.setStyleSheet("padding: 10px; background-color: #2d2d30; border-radius: 5px;")
        layout.addWidget(status_label)

        layout.addStretch()

        self.tabs.addTab(settings_widget, "⚙️ Settings")

    def extract_tasks_from_email(self):
        """Extract tasks from email content using AI"""
        email_text = self.ai_input.toPlainText().strip()

        if not email_text:
            QMessageBox.warning(self, "Empty", "Please paste an email!")
            return

        if not os.path.exists(self.current_model_path):
            self.ai_output.setPlainText("❌ No AI model configured! Go to Settings to select a model.")
            return

        self.ai_output.setPlainText("🤖 Analyzing email and extracting tasks...")

        # Better prompt for task extraction
        prompt = f"""Extract actionable tasks from this email. For each task, provide:
- Task name (clear and concise)
- Priority (high/medium/low)
- Due date if mentioned (YYYY-MM-DD format)

Email:
{email_text[:3000]}

Format your response like this:
TASK 1:
Name: [task name]
Priority: [high/medium/low]
Due: [date or "none"]
Description: [brief description]

TASK 2:
...

If there are no actionable tasks, say "NO TASKS FOUND"."""

        worker = AIWorker(self.current_model_path, prompt, 500)
        worker.finished.connect(self.on_tasks_extracted)
        worker.error.connect(lambda e: self.ai_output.setPlainText(f"❌ Error: {e}"))
        worker.start()

        self._worker = worker

    def on_tasks_extracted(self, response):
        """Handle AI response and display extracted tasks"""
        self.ai_output.setPlainText(response)
        self._extracted_tasks_raw = response

    def add_extracted_tasks(self):
        """Parse AI response and add tasks to todo list"""
        if not hasattr(self, '_extracted_tasks_raw'):
            QMessageBox.warning(self, "No Tasks", "Extract tasks first!")
            return

        response = self._extracted_tasks_raw

        if "NO TASKS FOUND" in response.upper():
            QMessageBox.information(self, "No Tasks", "AI didn't find any actionable tasks in the email.")
            return

        # Simple parsing - look for task patterns
        tasks_added = 0
        todos = self.load_todos()

        # Split by "TASK" markers
        task_blocks = response.split("TASK")[1:]  # Skip first empty split

        for block in task_blocks:
            try:
                # Extract fields using simple parsing
                lines = [l.strip() for l in block.split('\n') if l.strip()]

                task_data = {
                    'task': '',
                    'description': '',
                    'priority': 'medium',
                    'due_date': '',
                    'project': 'Personal'
                }

                for line in lines:
                    if line.startswith('Name:'):
                        task_data['task'] = line.replace('Name:', '').strip()
                    elif line.startswith('Priority:'):
                        priority = line.replace('Priority:', '').strip().lower()
                        if priority in ['high', 'medium', 'low']:
                            task_data['priority'] = priority
                    elif line.startswith('Due:'):
                        due = line.replace('Due:', '').strip()
                        if due.lower() != 'none':
                            task_data['due_date'] = due
                    elif line.startswith('Description:'):
                        task_data['description'] = line.replace('Description:', '').strip()

                # Only add if we got a task name
                if task_data['task']:
                    todos.append({
                        "task": task_data['task'],
                        "description": task_data['description'],
                        "project": task_data['project'],
                        "priority": task_data['priority'],
                        "due_date": task_data['due_date'],
                        "attachments": [],
                        "parent_id": None,
                        "created": datetime.now().isoformat(),
                        "completed": False
                    })
                    tasks_added += 1

            except Exception as e:
                continue  # Skip malformed tasks

        if tasks_added > 0:
            self.save_todos(todos)
            self.load_todos_display()
            QMessageBox.information(self, "Success",
                f"✅ Added {tasks_added} task(s) to your list!\n\nSwitch to the Tasks tab to see them.")

            # Clear the input for next email
            self.ai_input.clear()
            self.ai_output.clear()
        else:
            QMessageBox.warning(self, "Parsing Failed",
                "Could not parse tasks from AI response. Try extracting again or add tasks manually.")

    def add_task(self):
        """Add a new task manually"""
        task_text = self.task_input.text().strip()

        if not task_text:
            QMessageBox.warning(self, "Empty Task", "Please enter a task!")
            return

        priority = self.priority_combo.currentText().lower()

        todos = self.load_todos()
        todos.append({
            "task": task_text,
            "description": "",
            "project": "Personal",
            "priority": priority,
            "due_date": "",
            "attachments": [],
            "parent_id": None,
            "created": datetime.now().isoformat(),
            "completed": False
        })

        self.save_todos(todos)
        self.load_todos_display()
        self.task_input.clear()

    def load_todos_display(self):
        """Load and display todos in the table"""
        todos = self.load_todos()

        self.tasks_table.setRowCount(0)

        for idx, todo in enumerate(todos):
            if todo.get("completed", False):
                continue  # Skip completed tasks

            row = self.tasks_table.rowCount()
            self.tasks_table.insertRow(row)

            # Checkbox
            checkbox = QCheckBox()
            checkbox.stateChanged.connect(lambda state, i=idx: self.toggle_task(i, state))
            self.tasks_table.setCellWidget(row, 0, checkbox)

            # Task name
            self.tasks_table.setItem(row, 1, QTableWidgetItem(todo["task"]))

            # Priority
            priority_item = QTableWidgetItem(todo.get("priority", "medium").title())
            if todo.get("priority") == "high":
                priority_item.setForeground(Qt.GlobalColor.red)
            elif todo.get("priority") == "medium":
                priority_item.setForeground(Qt.GlobalColor.yellow)
            else:
                priority_item.setForeground(Qt.GlobalColor.green)
            self.tasks_table.setItem(row, 2, priority_item)

            # Due date
            self.tasks_table.setItem(row, 3, QTableWidgetItem(todo.get("due_date", "")))

            # Delete button
            btn_delete = QPushButton("🗑️")
            btn_delete.clicked.connect(lambda checked, i=idx: self.delete_task(i))
            self.tasks_table.setCellWidget(row, 4, btn_delete)

    def toggle_task(self, task_idx, state):
        """Toggle task completion status"""
        todos = self.load_todos()
        if task_idx < len(todos):
            todos[task_idx]["completed"] = (state == 2)  # Qt.Checked = 2
            self.save_todos(todos)
            self.load_todos_display()

    def delete_task(self, task_idx):
        """Delete a task"""
        todos = self.load_todos()
        if task_idx < len(todos):
            task_name = todos[task_idx]["task"]
            reply = QMessageBox.question(
                self, "Confirm Delete",
                f"Delete task: {task_name}?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                del todos[task_idx]
                self.save_todos(todos)
                self.load_todos_display()

    def load_todos(self):
        """Load todos from file"""
        if self.todos_file.exists():
            try:
                with open(self.todos_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_todos(self, todos):
        """Save todos to file"""
        with open(self.todos_file, 'w') as f:
            json.dump(todos, f, indent=2)

    def load_settings(self):
        """Load settings from file"""
        if self.settings_file.exists():
            try:
                with open(self.settings_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def save_settings(self):
        """Save settings to file"""
        self.current_model_path = self.model_path_input.text()

        settings = {
            "model_path": self.current_model_path
        }

        with open(self.settings_file, 'w') as f:
            json.dump(settings, f, indent=2)

        QMessageBox.information(self, "Success", "Settings saved!")

    def browse_model(self):
        """Browse for AI model file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select AI Model", "", "GGUF Models (*.gguf);;All Files (*)"
        )

        if file_path:
            self.model_path_input.setText(file_path)

    def apply_dark_theme(self):
        """Apply dark theme to the application"""
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #1e1e1e;
                color: #d4d4d4;
            }
            QLabel {
                color: #d4d4d4;
            }
            QLineEdit, QTextEdit, QComboBox {
                background-color: #2d2d30;
                color: #d4d4d4;
                border: 1px solid #3e3e42;
                padding: 5px;
                border-radius: 3px;
            }
            QPushButton {
                background-color: #0e639c;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 3px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1177bb;
            }
            QPushButton:pressed {
                background-color: #0d5689;
            }
            QTableWidget {
                background-color: #252526;
                alternate-background-color: #2d2d30;
                color: #d4d4d4;
                gridline-color: #3e3e42;
                border: 1px solid #3e3e42;
            }
            QHeaderView::section {
                background-color: #2d2d30;
                color: #d4d4d4;
                padding: 5px;
                border: 1px solid #3e3e42;
            }
            QTabWidget::pane {
                border: 1px solid #3e3e42;
                background-color: #1e1e1e;
            }
            QTabBar::tab {
                background-color: #2d2d30;
                color: #d4d4d4;
                padding: 8px 20px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #1e1e1e;
                border-bottom: 2px solid #0e639c;
            }
        """)


def main():
    app = QApplication(sys.argv)
    window = WorkAssistant()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

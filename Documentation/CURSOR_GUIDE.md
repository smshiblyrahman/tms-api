# 💡 Cursor AI IDE Workflow Guide

This guide outlines best practices and tips for developing with the Task Management API using the Cursor AI IDE, maximizing your productivity.

## 1. Leveraging AI Chat for Development

Cursor AI's integrated chat is your most powerful tool. Use it for:

- **Code Generation**: Ask the AI to generate new models, schemas, API endpoints, or test cases based on your requirements. *Example: "Generate a Pydantic schema for a `Comment` with `text` and `user_id` fields."*
- **Code Explanation**: Highlight a code block and ask the AI to explain its functionality, design patterns, or complex logic. *Example: "Explain this JWT authentication logic."*
- **Debugging**: Paste error messages or describe unexpected behavior. The AI can help pinpoint issues and suggest fixes. *Example: "I'm getting a 422 error on user creation. Here's my request body and schema. What's wrong?"*
- **Refactoring**: Ask for suggestions to improve code readability, performance, or adherence to best practices. *Example: "How can I refactor this `get_tasks` function to be more efficient?"*
- **Documentation**: Generate docstrings for functions, classes, or modules automatically.

## 2. Efficient File Navigation and Search

- **Go to Definition/References**: Use Cursor's built-in features (Cmd/Ctrl + Click) to jump to definitions of functions, classes, or variables, and find all their references across the codebase.
- **File Search (Cmd/Ctrl + P)**: Quickly open files by name.
- **Global Search (Cmd/Ctrl + Shift + F)**: Search for text across the entire project. Combine with regex for powerful searches.
- **`PROJECT_FILES.md`**: Keep this file open or refer to it frequently to understand the overall project structure and quickly locate relevant files.

## 3. Integrated Terminal Usage

Use the integrated terminal for all command-line operations:

- **Docker Commands**: `docker-compose up -d --build`, `docker-compose ps`, `docker-compose logs <service_name>`.
- **Alembic Migrations**: `docker-compose exec api alembic revision --autogenerate -m "message"`, `docker-compose exec api alembic upgrade head`.
- **Testing**: `docker-compose exec api pytest`, `docker-compose exec api pytest app/tests/test_tasks.py`.
- **Shell Scripts**: `./start.sh`, `./seed.sh`.

## 4. Linting and Formatting

- **Real-time Linting**: Cursor AI highlights syntax errors and potential issues as you type, helping you catch problems early.
- **Auto-formatting**: Configure your IDE to auto-format Python code with tools like Black or Ruff on save to maintain consistent code style. (Refer to `update-cursor-settings` skill if needed).

## 5. Version Control with Git (if applicable)

If your project is under Git:

- **Source Control View**: Use the integrated Git view to stage changes, commit, and manage branches.
- **Diff View**: Easily compare changes between different versions of a file.
- **AI Commit Messages**: Ask the AI to suggest commit messages based on your staged changes.

## 6. Testing Workflow

- **Write Tests First (TDD)**: Consider writing tests before implementing new features to guide your development.
- **Run Tests Frequently**: Execute tests from the integrated terminal after making changes to ensure nothing is broken.
- **Coverage Reports**: Generate and review test coverage reports to identify areas needing more testing.

## 7. Collaborative Development

- **Share Context**: If working in a shared environment, use Cursor's features (if available) to share your terminal, files, or AI chat context with teammates.
- **Code Reviews**: Leverage AI for initial code review suggestions before submitting for human review.

By following these guidelines, you can significantly enhance your development experience and efficiency within the Cursor AI IDE for the Task Management API project.

# AutoGen Framework

## Prerequisites

- Python 3.10 or later

## Virtual Environment Setup (Recommended)

This document records the setup steps for AutoGen based on the [official installation guide](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/installation.html).

### Option 1: Using venv

```bash
# Create virtual environment
python3 -m venv .venv

# Activate environment
source .venv/bin/activate    # Linux/Mac
.venv\Scripts\activate.bat   # Windows

# Deactivate when done
deactivate
```

## Installation

### Core Package

```bash
pip install -U "autogen-agentchat"
```

### OpenAI Model Client Extensions

```bash
pip install "autogen-ext[openai]"
```

### Azure OpenAI Support (Optional)

```bash
pip install "autogen-ext[azure]"
```
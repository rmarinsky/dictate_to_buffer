# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based macOS utility that enables voice dictation via keyboard shortcuts. The application records audio from the microphone, transcribes it using OpenAI's API, and copies/pastes the result to the clipboard. It's designed as a headless utility with keyboard-driven interaction.

## Architecture

The codebase follows SOLID principles with a clean, layered architecture:

### 🏗️ **Project Structure**
```
src/dictate_to_buffer/
├── main.py                      # Application entry point (bootstrapping only)
├── core/                        # Domain models and business logic
│   ├── interfaces.py           # Abstract interfaces (Dependency Inversion)
│   ├── models.py              # Data classes and domain entities
│   ├── orchestrator.py        # Main workflow coordinator
│   └── exceptions.py          # Custom exception hierarchy
├── services/                   # Service implementations
│   ├── audio_service.py       # Audio recording and optimization
│   ├── transcription_service.py # AI transcription
│   ├── clipboard_service.py   # Clipboard operations
│   └── system_info_service.py # System information display
├── infrastructure/             # External concerns and configuration
│   ├── cli.py                # Command-line interface
│   ├── config.py             # Configuration management
│   ├── container.py          # Dependency injection container
│   └── logging_config.py     # Logging configuration
└── utils/
    └── file_utils.py         # File management utilities
```

### 🎯 **SOLID Principles Applied**

- **Single Responsibility**: Each class has one reason to change
- **Open/Closed**: Extensions via interfaces, not modifications
- **Liskov Substitution**: All implementations are interchangeable
- **Interface Segregation**: Focused, specific interfaces
- **Dependency Inversion**: Depends on abstractions, not concretions

### 🔄 **Workflow**
1. **CLI** parses arguments and creates configuration
2. **Container** provides dependency-injected services
3. **Orchestrator** coordinates the complete dictation pipeline
4. **Services** handle specific responsibilities (audio, transcription, clipboard)
5. **File Manager** handles temporary file lifecycle

### Audio Optimization Features

The app includes intelligent audio optimization:
- **Speech activity detection** - Analyzes audio to detect actual speech vs silence
- **Dynamic compression** - Uses ffmpeg to compress audio files by 50%+ while maintaining quality
- **Quality presets** - Three presets (high/medium/low) balancing quality vs file size
- **Automatic optimization** - Seamlessly optimizes files before sending to OpenAI API for faster uploads

## Usage

### Basic Commands
```bash
# Show all available options
dictate --help

# Start recording with default settings (medium quality, 60s max)
dictate

# Use different quality presets
dictate --quality high    # 22kHz/64kbps (larger files, best quality)
dictate --quality low     # 12kHz/24kbps (smaller files, acceptable quality)

# Set maximum recording duration
dictate --duration 30     # Record for max 30 seconds

# Disable audio optimization (keep original WAV files)
dictate --no-optimize

# Never auto-paste (only copy to clipboard)
dictate --no-paste

# Enable verbose output for debugging
dictate --verbose

# Show system information and requirements
dictate --info

# Show version
dictate --version
```

## Development Commands

### Installation
```bash
# Install with development dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

### Code Quality
```bash
# Format code
black src/
isort src/

# Lint and fix issues
ruff check src/ --fix

# Type checking
mypy src/

# Run all pre-commit hooks
pre-commit run --all-files
```

### Testing
```bash
# Run tests (if pytest is set up)
pytest
```

### Build and Distribution
```bash
# Build package
python -m build

# Install locally for testing
pip install -e .
```

## Environment Setup

### Required Dependencies
1. **OpenAI API key** for transcription:
```bash
export OPENAI_API_KEY="your_api_key_here"
```

Or create a `.env` file in the project root with:
```
OPENAI_API_KEY=your_api_key_here
```

2. **ffmpeg** for audio optimization (optional but recommended):
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# The app will work without ffmpeg but won't optimize file sizes
```

## Key Dependencies

- **openai**: For audio transcription via gpt-4o-transcribe model
- **sounddevice**: For audio recording from microphone
- **pynput**: For keyboard monitoring and auto-paste functionality
- **pyperclip**: For clipboard operations
- **scipy**: For WAV file operations
- **numpy**: Required by sounddevice for audio data handling

## macOS Permissions

The application requires specific macOS permissions:
- **Microphone access** - For audio recording
- **Accessibility permissions** - For keyboard monitoring and auto-paste

Permission request dialogs are handled automatically in audio.py.

## Code Quality Configuration

The project uses:
- **Black** for code formatting (line length: 120)
- **isort** for import sorting (black profile)
- **Ruff** for linting (Pyflakes, pycodestyle, isort rules)
- **mypy** for type checking (strict mode enabled)
- **pre-commit** hooks for automated quality checks

Configuration is centralized in pyproject.toml.

# Dictate to Buffer

A headless macOS utility that enables voice dictation via keyboard commands. Record audio, transcribe it using OpenAI's API, and automatically paste the result into any application.

## Features

- 🎙️ **Smart audio recording** with configurable quality presets
- 🎬 **Video transcription** - Extract audio from videos and transcribe to markdown
- 🗣️ **AI-powered transcription** using OpenAI's gpt-4o-transcribe model
- 📋 **Automatic clipboard integration** with optional auto-paste (voice mode)
- 🗜️ **Audio optimization** - Compresses files by 50%+ for faster uploads
- ⚡ **Keyboard-driven** - Stop recording with Esc/Enter (auto-paste) or Ctrl+C (clipboard only)
- 🔒 **Privacy-focused** - All temporary files are deleted after transcription

## Requirements

- macOS 11+
- Python 3.9 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- ffmpeg (optional, for audio optimization)

## Installation

### 1. Install ffmpeg (optional but recommended)

ffmpeg enables audio compression which reduces file sizes by 50%+ and speeds up uploads:

```bash
brew install ffmpeg
```

### 2. Clone and install the package

**Option A: Using a virtual environment (recommended)**

```bash
git clone https://github.com/rmarinsky/dictate-to-buffer.git
cd dictate-to-buffer

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install the package
pip install -e .
```

**Option B: Using pipx (for isolated installation)**

```bash
git clone https://github.com/rmarinsky/dictate-to-buffer.git
cd dictate-to-buffer

# Install pipx if you don't have it
brew install pipx

# Install the package
pipx install -e .
```

### 3. Configure your OpenAI API key

**Option A: Environment variable**

```bash
export OPENAI_API_KEY="your_api_key_here"

# To make it permanent, add to your shell profile
echo 'export OPENAI_API_KEY="your_api_key_here"' >> ~/.zshrc
source ~/.zshrc
```

**Option B: .env file**

Create a `.env` file in the project directory:

```bash
echo 'OPENAI_API_KEY=your_api_key_here' > .env
```

### 4. Grant macOS permissions

When you first run the app, macOS will request:
- **Microphone access** - Required for audio recording
- **Accessibility permissions** - Required for auto-paste functionality

## Usage

### Voice Dictation Mode

```bash
# Start recording with default settings (medium quality, 60s max)
dictate

# Use different quality presets
dictate --quality high    # 22kHz/64kbps (larger files, best quality)
dictate --quality medium  # 16kHz/32kbps (balanced, default)
dictate --quality low     # 12kHz/24kbps (smaller files, acceptable quality)

# Set maximum recording duration
dictate --duration 30     # Record for max 30 seconds

# Disable audio optimization (keep original WAV files)
dictate --no-optimize

# Disable auto-paste (only copy to clipboard)
dictate --no-paste

# Enable verbose output for debugging
dictate --verbose
```

### Video Transcription Mode

```bash
# Transcribe a video file (saves to auto-generated markdown file)
dictate --video meeting.mp4

# Specify custom output file
dictate --video lecture.mov --output notes.md

# Use with quality settings (affects audio extraction)
dictate --video interview.webm --quality high

# Verbose mode to see detailed processing steps
dictate --video presentation.avi --verbose

# Supported formats: MP4, MOV, AVI, MKV, WEBM, FLV, WMV, M4V
```

### System Commands

```bash
# Show system information and requirements
dictate --info

# Show version
dictate --version

# Show all available options
dictate --help
```

### Keyboard Controls (Voice Mode Only)

When recording audio, you can stop in two ways:

- **`Esc` or `Enter`**: Stop recording, transcribe, copy to clipboard, and **auto-paste** at cursor position
- **`Ctrl+C`**: Stop recording, transcribe, copy to clipboard only (**no auto-paste**)

*Note: Video mode does not use keyboard controls - it processes the entire video file.*

### Command-Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `--video VIDEO_FILE` | - | Process video file and transcribe audio to markdown |
| `--output, -o FILE` | auto | Output markdown file for video transcription |
| `--quality {high\|medium\|low}` | `medium` | Audio quality preset (affects file size and quality) |
| `--duration, -d SECONDS` | `60` | Maximum recording duration in seconds (voice mode) |
| `--no-optimize` | `false` | Skip audio compression (keeps larger WAV files) |
| `--no-paste` | `false` | Never auto-paste (only copy to clipboard, voice mode) |
| `--verbose, -v` | `false` | Enable verbose output for debugging |
| `--info` | - | Show system information and exit |
| `--version` | - | Show version and exit |

## How It Works

### Voice Dictation Workflow

1. **Start Recording**: Run `dictate` command
2. **Speak**: Record your message (up to 60 seconds by default)
3. **Stop Recording**: Press `Esc`/`Enter` (auto-paste) or `Ctrl+C` (clipboard only)
4. **Processing**: Audio is optimized and sent to OpenAI's API
5. **Output**: Transcribed text is copied to clipboard and optionally pasted

### Video Transcription Workflow

1. **Provide Video**: Run `dictate --video your_video.mp4`
2. **Extract Audio**: ffmpeg extracts audio from video to temporary file
3. **Transcribe**: Audio is sent to OpenAI's API for transcription
4. **Save**: Transcription is saved to markdown file with metadata
5. **Cleanup**: Temporary audio file is automatically deleted

**Output Format** (Video Mode):
```markdown
# Transcription: video_name.mp4

**Date:** 2025-11-17 14:30:22
**Source:** /path/to/video.mp4

---

[Transcribed text here...]
```

## Development

### Install development dependencies

```bash
# Activate your virtual environment first
source venv/bin/activate

# Install dev dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

### Code quality tools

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

### Build and distribution

```bash
# Build package
python3 -m build

# Install locally for testing
pip install -e .
```

## Troubleshooting

### 1. Command not found: dictate

If you used a virtual environment, make sure it's activated:

```bash
source venv/bin/activate
```

If you used pipx, ensure pipx's bin directory is in your PATH:

```bash
pipx ensurepath
```

### 2. ModuleNotFoundError

Reinstall the package in development mode:

```bash
pip install -e .
```

### 3. OpenAI API errors

- Verify your API key is set: `echo $OPENAI_API_KEY`
- Check your OpenAI account has credits: https://platform.openai.com/usage
- Ensure you have access to the API (some accounts may be restricted)

### 4. Permission denied / Microphone not working

Go to System Settings > Privacy & Security > Microphone and enable access for Terminal or your Python executable.

### 5. ffmpeg not found

ffmpeg is required for:
- Audio optimization (compresses files for faster uploads)
- **Video transcription** (extracts audio from video files)

Install it with:

```bash
brew install ffmpeg
```

### 6. Video file format not supported

Supported video formats: MP4, MOV, AVI, MKV, WEBM, FLV, WMV, M4V

If your video format isn't supported, convert it first:

```bash
ffmpeg -i input.format output.mp4
```

## Architecture

This project follows SOLID principles with a clean, layered architecture:

- **Core Layer** - Domain models, interfaces, and business logic
- **Services Layer** - Audio recording, transcription, clipboard operations
- **Infrastructure Layer** - CLI, configuration, dependency injection, logging
- **Utils Layer** - File management and utilities

See `CLAUDE.md` for detailed architecture documentation.

## License

MIT

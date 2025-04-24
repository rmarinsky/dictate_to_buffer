# Dictate to Buffer

A headless macOS utility that allows you to trigger audio dictation via a keyboard shortcut, transcribe it using AI, and copy the result to your clipboard.

## Features

- Record audio from your microphone with a keyboard shortcut (Cmd+Shift+D)
- Transcribe the audio using either OpenAI's Whisper model or the OpenAI API with gpt-4o-transcribe model
- Apply smart formatting (punctuation, capitalization)
- Copy the transcribed text to your clipboard
- Paste the text automatically where your cursor is

## Requirements

- macOS (tested on macOS 11+)
- Python 3.9 or higher
- ffmpeg (required for audio processing)
- OpenAI API key (required for OpenAI API transcription)

## Installation

1. Install ffmpeg (required for Whisper):

```bash
brew install ffmpeg
```

2. Install from source:

```bash
git clone https://github.com/yourusername/dictate-to-buffer.git
cd dictate-to-buffer
pip3 install -e .
```

3. Set up your OpenAI API key (required for OpenAI API transcription):

```bash
# Set the API key in your environment
export OPENAI_API_KEY=your_api_key_here

# Or add it to your shell profile (~/.bashrc, ~/.zshrc, etc.)
echo 'export OPENAI_API_KEY=your_api_key_here' >> ~/.zshrc
```

## Usage

### Command Line

Run the tool from the command line:

```bash
dictate
```

This will start the application in the background. Press `Esc`, `Enter`, or `Ctrl+C` to stop recording. Behavior depends on which key you use:

### Keyboard Shortcuts

- `Esc` or `Enter`: Stop recording, copy to buffer, and automatically paste at cursor position
- `Ctrl+C`: Stop recording and only copy to buffer (no auto-paste)

### Auto-Paste Feature

The auto-paste feature works automatically based on which key you press to stop recording:

- If you press `Esc` or `Enter`, the text will be automatically pasted at your cursor position
- If you press `Ctrl+C`, the text will only be copied to your clipboard (no auto-paste)

## Configuration

You can configure the application by passing command-line arguments:

```bash

dictate
```

This script will:

1. Record audio from your microphone for 5 seconds
2. Transcribe the audio using the OpenAI API with gpt-4o-transcribe model
3. Print the transcribed text

Note: You need to have an OpenAI API key set in your environment variables (OPENAI_API_KEY) for this to work.

4. **OpenAI API issues**:
   - Ensure you have set the OPENAI_API_KEY environment variable
   - Check that your API key is valid and has access to the gpt-4o-transcribe model
   - If you see an error about the API key, check your OpenAI account for billing issues or rate limits

## License

MIT

# Dictate to Buffer

A headless macOS utility that allows you to trigger audio dictation via a keyboard shortcut, transcribe it using AI, and
copy the result to your clipboard.

## Features

- Record audio from your microphone with a keyboard shortcut (Cmd+Shift+D)
- Record system audio (what you hear) using a virtual audio device
- Record from both microphone and system audio simultaneously into a single file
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
# Record from microphone (default)
dictate

# List available audio devices
dictate --list-devices

# Record from a specific device (e.g., device ID 3)
dictate --device 3

# Record system audio (using a virtual audio device)
dictate --system-audio --device 3

# Record from both microphone and system audio simultaneously
dictate --mixed --mic-device 0 --system-device 3
```

This will start the application in the background. Press `Esc`, `Enter`, or `Ctrl+C` to stop recording. Behavior depends
on which key you use:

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
# List available audio devices
dictate --list-devices

# Record from a specific device
dictate --device 3

# Record system audio
dictate --system-audio --device 3

# Record from both microphone and system audio simultaneously
dictate --mixed --mic-device 0 --system-device 3
```

The application will:

1. Record audio from your microphone (or system audio) for up to 60 seconds
2. Transcribe the audio using the OpenAI API with gpt-4o-transcribe model
3. Copy the transcribed text to your clipboard and optionally paste it

Note: You need to have an OpenAI API key set in your environment variables (OPENAI_API_KEY) for this to work.

### Recording System Audio

To record system audio (what you hear) on macOS, you need to set up a virtual audio device:

1. Install a virtual audio device
   like [BlackHole](https://github.com/ExistentialAudio/BlackHole), [Soundflower](https://github.com/mattingalls/Soundflower),
   or [Loopback](https://rogueamoeba.com/loopback/):
   ```bash
   # Example for BlackHole
   brew install blackhole-2ch
   ```

2. Configure your macOS sound settings:
    - Open System Preferences/Settings > Sound
    - Set the Output to your virtual audio device (e.g., BlackHole 2ch)
    - Any audio played on your system will now be routed through this virtual device

3. For applications like Apple Music, Google Chrome, or other browsers:
    - Make sure the application is using the system's default output device
    - In some applications, you may need to explicitly select the output device:
        - In Chrome: Settings > Advanced > System > Use system audio device
        - In Apple Music: Music > Settings > Playback > Output Device > Select your virtual audio device

4. For a more advanced setup with both monitoring and recording:
    - Use Audio MIDI Setup (found in Applications > Utilities)
    - Create a Multi-Output Device that includes both your speakers/headphones and the virtual audio device
    - Set this Multi-Output Device as your system's default output
    - This allows you to hear the audio while also routing it to the virtual device for recording

5. List available audio devices to find the ID of your virtual audio device:
   ```bash
   dictate --list-devices
   ```

6. Record system audio using the virtual audio device:
   ```bash
   dictate --system-audio --device ID
   ```
   Replace `ID` with the device ID of your virtual audio device.

7. When you're done, remember to set your sound output back to your speakers or headphones.

### Recording from Both Microphone and System Audio Simultaneously

To record from both your microphone and system audio at the same time:

1. Set up a virtual audio device for system audio as described in the previous section.

2. List available audio devices to find the IDs of both your microphone and the virtual audio device:
   ```bash
   dictate --list-devices
   ```

3. Record from both sources simultaneously:
   ```bash
   dictate --mixed --mic-device MIC_ID --system-device SYSTEM_ID
   ```
   Replace `MIC_ID` with the device ID of your microphone and `SYSTEM_ID` with the device ID of your virtual audio
   device.

4. The application will record from both sources and mix them into a single audio file before transcribing.

5. When you're done, remember to set your sound output back to your speakers or headphones.

### OpenAI API issues

If you encounter issues with the OpenAI API:

- Ensure you have set the OPENAI_API_KEY environment variable
- Check that your API key is valid and has access to the gpt-4o-transcribe model
- If you see an error about the API key, check your OpenAI account for billing issues or rate limits

## License

MIT

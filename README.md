# Lecture Voice-to-Notes Generator

A local Streamlit application that converts lecture audio/video into structured notes, quizzes, and flashcards using OpenAI's Whisper (Speech-to-Text) and Google's Gemini Pro (Generative AI).

## Features
- **Accurate Transcription**: Uses locally running Whisper models.
- **Smart Notes**: Generates structured, exam-focused notes using Gemini.
- **Study Aids**: Automatically creates quizzes and flashcards.
- **Privacy Focus**: Runs locally (except for the API call to Gemini).
- **Format Support**: Upload MP3, WAV, M4A, or MP4 files.

## Prerequisites
- Python 3.8 or higher.
- A free [Google Gemini API Key](https://aistudio.google.com/app/apikey).
- [FFmpeg](https://ffmpeg.org/download.html) installed and added to your system PATH (required by Whisper).

## Installation

1.  **Clone/Download this project**:
    Ensure you have the folder structure as described.

2.  **Install Dependencies**:
    Open a terminal in the project folder and run:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the App**:
    ```bash
    streamlit run app.py
    ```

## Usage

1.  **Enter API Key**:
    - When the app launches, look at the sidebar.
    - Paste your [Google Gemini API Key](https://aistudio.google.com/app/apikey) into the input field.
    - The app will validate and save it for the session.

2.  **Using the App**:
    - Select a Whisper model size (starts with 'base').
    - Upload an audio file.
    - Click **Transcribe**.
    - Once transcribed, click **Generate Notes**, **Quiz**, or **Flashcards**.
    - Download your study materials!

## Troubleshooting
- **FFmpeg Error**: If you see an error about `ffmpeg`, ensure it is installed and in your system PATH.
- **Model Download**: The first time you run a transcription, Whisper will download the model. This might take a few minutes depending on your internet speed.

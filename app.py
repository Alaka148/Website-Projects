
import datetime
import os
import smtplib
import subprocess
import sys
import urllib.parse
import webbrowser

import pyttsx3
import speech_recognition as sr
import wikipedia

ASSISTANT_NAME = "Jarvis"          
USER_NAME = ""                     

EMAIL_ADDRESS = os.getenv("ASSISTANT_EMAIL", "")
EMAIL_PASSWORD = os.getenv("ASSISTANT_EMAIL_PASSWORD", "")
WOLFRAM_APP_ID = os.getenv("WOLFRAM_APP_ID", "")

CONTACTS = {
    "default": "someone@gmail.com",
    
}

PATHS = {
    "games": r"C:\Games",
    "desktop": r"C:\Users\YourName\Desktop",
    "folders": r"C:\Users\YourName\Desktop\FOLDER",
    "program files": r"C:\Program Files",
    "c drive": "C:\\",
    "word": r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Microsoft Office 2013\Word 2013",
    "notepad": r"C:\Program Files\Notepad++\notepad++.exe",
    "python": r"C:\Users\YourName\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Anaconda3 (64-bit)\Spyder (anaconda3)",
}

WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "stackoverflow": "https://stackoverflow.com",
}

MUSIC_URL = "https://open.spotify.com/collection/tracks"
VOICE_INDEX = 1  
engine = pyttsx3.init("sapi5")
voices = engine.getProperty("voices")
engine.setProperty("voice", voices[VOICE_INDEX if VOICE_INDEX < len(voices) else 0].id)


def speak(text):
    print(f"{ASSISTANT_NAME}: {text}")
    engine.say(text)
    engine.runAndWait()


def wish_me():
    hour = datetime.datetime.now().hour
    if hour < 12:
        greeting = "Good Morning"
    elif hour < 18:
        greeting = "Good Afternoon"
    else:
        greeting = "Good Evening"
    if USER_NAME:
        greeting += f", {USER_NAME}"
    speak(f"{greeting}! I am {ASSISTANT_NAME}. Please tell me how may I help you.")


def take_command():
    """Listen to the microphone and return the recognised text (lowercase).
    Returns an empty string if nothing was understood."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source, duration=0.5)
        r.pause_threshold = 1
        try:
            audio = r.listen(source, timeout=8, phrase_time_limit=15)
        except sr.WaitTimeoutError:
            return ""

    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language="en-in")
        print(f"User said: {query}\n")
        return query.lower()
    except sr.UnknownValueError:
        speak("Sorry, I did not catch that. Can you repeat?")
    except sr.RequestError:
        speak("I can't reach the speech service. Please check your internet.")
    return ""


def save_note(text):
    file_name = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S") + "-note.txt"
    with open(file_name, "w", encoding="utf-8") as f:
        f.write(text)
    subprocess.Popen(["notepad.exe", file_name])


def send_email(to, content):
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        raise RuntimeError("Email credentials are not set in environment variables.")
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.ehlo()
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.sendmail(EMAIL_ADDRESS, to, content)


def take_photo(filename="img.jpg"):
    import cv2 

    cam = cv2.VideoCapture(0)
    ok, frame = cam.read()
    cam.release()
    if ok:
        cv2.imwrite(filename, frame)
        speak("Photo saved.")
    else:
        speak("I could not access the camera.")


def ask_wolfram(question):
    import wolframalpha

    if not WOLFRAM_APP_ID:
        raise RuntimeError("WOLFRAM_APP_ID is not set.")
    client = wolframalpha.Client(WOLFRAM_APP_ID)
    res = client.query(question)
    return next(res.results).text


def open_path(name):
    speak(f"Opening {name}")
    try:
        os.startfile(PATHS[name])
    except Exception:
        speak(f"Sorry, I could not open {name}. Please check the path.")


def handle(query):
    """Run one command. Returns False if the assistant should quit."""

    if any(w in query for w in ("quit", "exit", "bye", "abort", "stop listening")):
        speak("Goodbye!")
        return False

    if "wikipedia" in query:
        speak("Searching Wikipedia...")
        topic = query.replace("wikipedia", "").strip()
        try:
            result = wikipedia.summary(topic, sentences=2)
            speak("According to Wikipedia")
            speak(result)
        except wikipedia.DisambiguationError:
            speak("That topic is too broad. Please be more specific.")
        except wikipedia.PageError:
            speak("I could not find that on Wikipedia.")
        except Exception:
            speak("Something went wrong while searching Wikipedia.")

    elif "open google" in query:
        speak("What should I search on Google?")
        term = take_command()
        if term:
            webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(term))
        else:
            webbrowser.open(WEBSITES["google"])

    elif "open youtube" in query:
        webbrowser.open(WEBSITES["youtube"])

    elif "open stackoverflow" in query or "open stack overflow" in query:
        webbrowser.open(WEBSITES["stackoverflow"])

    elif query.startswith("search"):
        term = query.replace("search", "", 1).strip()
        if term:
            webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(term))
        else:
            speak("What should I search for?")

    elif "play music" in query:
        speak("Opening Spotify")
        webbrowser.open(MUSIC_URL)

    elif "camera" in query or "take a photo" in query:
        take_photo()
    elif "open word" in query:
        open_path("word")
    elif "open games" in query:
        open_path("games")
    elif "open desktop" in query:
        open_path("desktop")
    elif "open program files" in query:
        open_path("program files")
    elif "open folders" in query:
        open_path("folders")
    elif "c drive" in query:
        open_path("c drive")
    elif "open notepad" in query:
        open_path("notepad")
    elif "open python" in query:
        open_path("python")

    elif "note" in query:
        speak("What should I write?")
        text = take_command()
        if text:
            save_note(text)
            speak("Note saved.")

    elif "maths" in query or "calculate" in query:
        speak("What do you need help with?")
        question = take_command()
        if question:
            try:
                answer = ask_wolfram(question)
                speak(answer)
            except Exception:
                speak("Sorry, I could not find an answer for that.")

    elif "the time" in query:
        str_time = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {str_time}")

    elif "the date" in query:
        speak("Today is " + datetime.datetime.now().strftime("%A, %d %B %Y"))

    elif query.startswith("how to") or "wikihow" in query:
        try:
            from pywikihow import search_wikihow  

            results = search_wikihow(query.replace("wikihow", "").strip(), 1)
            if results:
                results[0].print()
                speak(results[0].summary)
            else:
                speak("I could not find a guide for that.")
        except Exception:
            speak("Sorry, the how-to feature is not working right now.")

    elif "email" in query:
        recipient = CONTACTS["default"]
        for name, address in CONTACTS.items():
            if name != "default" and name in query:
                recipient = address
                break
        try:
            speak("What should I say?")
            content = take_command()
            if not content:
                speak("I did not get the message, so I cancelled the email.")
            else:
                send_email(recipient, content)
                speak("Email has been sent!")
        except Exception as e:
            print(e)
            speak("Sorry, I am not able to send this email.")

    return True


if __name__ == "__main__":
    wish_me()
    running = True
    while running:
        command = take_command()
        if command:
            running = handle(command)
    sys.exit()
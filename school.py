import speech_recognition as sr
import tkinter as tk
class SpeechRecognizerGUI:
    def __init__(self, master):
        self.master = master
        master.title("语音识别器")
        self.label = tk.Label(master, text="请开始说话")
        self.label.pack()
        self.text = tk.Text(master, height=10, width=50)
        self.text.pack()
        self.button = tk.Button(master, text="开始录音", command=self.start_recording)
        self.button.pack()
    def start_recording(self):
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            audio = recognizer.listen(source)
        try:
            # text = recognizer.recognize_google(audio, language='zh-CN')
            text = recognizer.recognize_sphinx(audio, language='zh-CN')
            self.text.insert(tk.END, text)
        except sr.UnknownValueError:
            self.text.insert(tk.END, "抱歉，无法识别您的语音")
        except sr.RequestError as e:
            self.text.insert(tk.END, "无法连接到Google Speech Recognition服务；{0}".format(e))
root = tk.Tk()
app = SpeechRecognizerGUI(root)
root.mainloop()
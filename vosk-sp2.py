import os
import pyaudio
import json
from vosk import Model, KaldiRecognizer
import tkinter as tk
import threading

class SpeechRecognizerGUI:
    def __init__(self, master):
        self.master = master
        master.title("语音识别器")
        self.label = tk.Label(master, text="请开始说话")
        self.label.pack()
        self.text = tk.Text(master, height=10, width=50)
        self.text.pack()
        self.button = tk.Button(master, text="开始输入", command=self.start_recording)
        self.button.pack()
        self.button2 = tk.Button(master, text="停止输入", command=self.stop_recording)
        self.button2.pack()

        # 初始化模型（需提前下载中文模型）
        model_path = "vosk-model-zh-cn-0.22"
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"请从Vosk官网下载中文模型并解压到{model_path}")

        model = Model(model_path)
        self.recognizer = KaldiRecognizer(model, 16000)
        self.p = None
        self.stream = None
        self.is_recording = False
        self.p = pyaudio.PyAudio()
    def start_recording(self):
        if self.is_recording:
            return
            
        
        # 添加 exception_on_overflow=False 来避免溢出错误
        self.stream = self.p.open(format=pyaudio.paInt16,
                                  channels=1,
                                  rate=16000,
                                  input=True,
                                  frames_per_buffer=8000,
                                  )  # 关键修复
        self.is_recording = True
    
        # 在新线程中运行识别循环
        self.recognition_thread = threading.Thread(target=self.recognition_loop)
        self.recognition_thread.daemon = True
        self.recognition_thread.start()
    def recognition_loop(self):
        while self.is_recording:
            try: 
                data = self.stream.read(4000)
                if self.recognizer.AcceptWaveform(data):
                    result = self.recognizer.Result()
                    print("识别结果:", json.loads(result)["text"])
                    text_result = json.loads(result)["text"]
                    # self.text.insert(tk.END, text_result + "\n")
                    # self.text.see(tk.END)  # 自动滚动到最新内容
                    self.master.after(0, lambda: self.update_text_display(text_result))

                    chinese_numbers = chinese_to_arabic(result)
                    print("Arb识别结果:", chinese_numbers)
            except Exception as e:
                print(f"录音处理出错: {e}")
                break      
    def update_text_display(self, text):
        self.text.insert(tk.END, text + "\n")
        self.text.see(tk.END) 
    def stop_recording(self):
        self.is_recording = False
        
        # 等待识别线程结束
        if self.recognition_thread and self.recognition_thread.is_alive():
            self.recognition_thread.join(timeout=1.0)  # 等待最多1秒
            
        # 安全地关闭音频流
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
            except:
                pass  # 忽略关闭时的错误
            self.stream = None
            
        if self.p:
            try:
                self.p.terminate()
            except:
                pass  # 忽略终止时的错误
            self.p = None
            
        self.recognition_thread = None
        # self.stream.stop_stream()
        # self.stream.close()
        # self.p.terminate()

# Your chinese_to_arabic function remains unchanged
chinese_num_map = {
    '零': 0, '一': 1, '二': 2, '三': 3, '四': 4,
    '五': 5, '六': 6, '七': 7, '八': 8, '九': 9,
    '十': 10, '百': 100, '千': 1000, '万': 10000, '亿': 100000000
}

def chinese_to_arabic(chinese_str):
    """
    改进版中文数字转阿拉伯数字
    """
    if not chinese_str:
        return 0
        
    if chinese_str == '十':
        return 10
        
    units = {'十': 10, '百': 100, '千': 1000, '万': 10000, '亿': 100000000}
    nums = {'零': 0, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9}
    
    result = 0
    temp_num = 0
    temp_unit = 1
    
    for char in chinese_str:
        if char in nums:
            temp_num = nums[char]
        elif char in units:
            unit_value = units[char]
            if unit_value >= 10000:  # 万或亿
                result += temp_num * temp_unit
                result *= unit_value
                temp_num = 0
                temp_unit = 1
            else:  # 十、百、千
                result += temp_num * unit_value
                temp_num = 0
                
    result += temp_num
    return result

if __name__ == '__main__':
    root = tk.Tk()
    app = SpeechRecognizerGUI(root)
    root.mainloop()
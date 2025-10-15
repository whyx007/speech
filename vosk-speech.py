
import os
import pyaudio
import json
from vosk import Model, KaldiRecognizer
# import re

import tkinter as tk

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

        self.stream = None
        # 初始化模型（需提前下载中文模型）
        model_path = "vosk-model-zh-cn-0.22"
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"请从Vosk官网下载中文模型并解压到{model_path}")

        model = Model(model_path)
        self.recognizer = KaldiRecognizer(model, 16000)

    def start_recording(self):
           self.p = pyaudio.PyAudio()
           self.stream = self.p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=16000,
                    input=True,
                    frames_per_buffer=8000)

    def stop_recording(self):       
            try:
                while True:
                    data = self.stream.read(4000)
                    if self.recognizer.AcceptWaveform(data):
                        result = self.recognizer.Result()
                        self.text.insert(tk.END, result)

                        print("识别结果:", json.loads(result)["text"])

                        chinese_numbers = chinese_to_arabic(result)
                        print("Arb识别结果:", chinese_numbers)  
            except Exception as e:
                print(f"录音处理出错: {e}")

            self.stream.stop_stream()
            self.stream.close()
            self.p.terminate()
        # recognizer = sr.Recognizer()
        # with sr.Microphone() as source:
        #     audio = recognizer.listen(source)
        # try:
        #     # text = recognizer.recognize_google(audio, language='zh-CN')
        #     text = recognizer.recognize_sphinx(audio, language='zh-CN')
        #     self.text.insert(tk.END, text)
        # except sr.UnknownValueError:
        #     self.text.insert(tk.END, "抱歉，无法识别您的语音")
        # except sr.RequestError as e:
        #     self.text.insert(tk.END, "无法连接到Google Speech Recognition服务；{0}".format(e))
# root = tk.Tk()
# app = SpeechRecognizerGUI(root)
# root.mainloop()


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
        
    # 特殊情况处理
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

# def extract_and_combine_numbers(text):
#     """
#     提取并组合文本中的中文数字
#     """
#     # 先提取所有中文数字字符
#     all_chinese_digits = '零一二三四五六七八九十百千万亿'
#     combined_numbers = []
#     current_number = ""
    
#     for char in text:
#         if char in all_chinese_digits:
#             current_number += char
#         else:
#             if current_number:
#                 combined_numbers.append(current_number)
#                 current_number = ""
    
#     # 添加最后一个数字（如果有）
#     if current_number:
#         combined_numbers.append(current_number)
        
#     return combined_numbers
# def extract_chinese_numbers(text):
#     """
#     从文本中提取中文数字
#     """
#     # 匹配连续的中文数字字符
#     pattern = r'[零一二三四五六七八九十百千万亿]+'
#     numbers = re.findall(pattern, text)
#     return numbers

# def chinese_to_arabic_improved(chinese_str):
#     """
#     改进的中文数字转阿拉伯数字函数
#     """
#     if not chinese_str:
#         return 0
    
#     # 特殊情况处理
#     if chinese_str == '十':
#         return 10
    
#     units = {'十': 10, '百': 100, '千': 1000, '万': 10000, '亿': 100000000}
#     nums = {'零': 0, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9}
    
#     result = 0
#     temp_num = 0
    
#     for i, char in enumerate(chinese_str):
#         if char in nums:
#             if i + 1 < len(chinese_str) and chinese_str[i+1] in units:
#                 # 如果下一个字符是单位，则当前数字需要乘以单位
#                 temp_num = nums[char]
#             else:
#                 # 否则直接加到结果中
#                 result += nums[char]
#         elif char in units:
#             if temp_num == 0 and char == '十':
#                 # 处理"十三"这样的情况
#                 temp_num = 1
#             result += temp_num * units[char]
#             temp_num = 0
    
#     result += temp_num
#     return result

# def extract_chinese_numbers_properly(text):
#     """
#     正确提取文本中的中文数字组合
#     """
#     # 定义所有中文数字字符
#     chinese_digits = '零一二三四五六七八九'
#     chinese_units = '十百千万亿'
#     all_chinese_nums = chinese_digits + chinese_units
    
#     # 提取所有连续的中文数字字符序列
#     import re
#     pattern = r'[零一二三四五六七八九十百千万亿]+'
#     numbers = re.findall(pattern, text)
#     return numbers

# def chinese_to_arabic_complete(chinese_str):
#     """
#     完整的中文数字转阿拉伯数字实现
#     """
#     if not chinese_str:
#         return 0
    
#     # 数字映射
#     nums = {'零': 0, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9}
#     units = {'十': 10, '百': 100, '千': 1000, '万': 10000, '亿': 100000000}
    
#     # 特殊情况
#     if chinese_str == '十':
#         return 10
    
#     result = 0
#     temp_num = 0
    
#     i = 0
#     while i < len(chinese_str):
#         char = chinese_str[i]
        
#         if char in nums:
#             # 查看下一个字符是否为单位
#             if i + 1 < len(chinese_str) and chinese_str[i+1] in units:
#                 temp_num = nums[char]
#             else:
#                 # 如果不是单位或者是最后一个字符
#                 if char == '零':
#                     # 零特殊处理
#                     pass
#                 else:
#                     result += nums[char]
#         elif char in units:
#             unit_val = units[char]
            
#             # 处理万和亿
#             if unit_val >= 10000:
#                 if temp_num > 0 or result > 0:
#                     result = (result + temp_num) * unit_val
#                 else:
#                     result *= unit_val
#                 temp_num = 0
#             else:
#                 # 处理十、百、千
#                 if temp_num == 0 and char == '十':
#                     temp_num = 1
#                 result += temp_num * unit_val
#                 temp_num = 0
        
#         i += 1
    
#     result += temp_num
#     return result

if __name__ == '__main__':
    root = tk.Tk()
    app = SpeechRecognizerGUI(root)
    root.mainloop()
    # # 初始化模型（需提前下载中文模型）
    # model_path = "vosk-model-zh-cn-0.22"
    # if not os.path.exists(model_path):
    #     raise FileNotFoundError(f"请从Vosk官网下载中文模型并解压到{model_path}")

    # model = Model(model_path)
    # recognizer = KaldiRecognizer(model, 16000)

    # # 音频流配置
    # p = pyaudio.PyAudio()
    # stream = p.open(format=pyaudio.paInt16,
    #                 channels=1,
    #                 rate=16000,
    #                 input=True,
    #                 frames_per_buffer=8000)

    # print("开始录音（按Ctrl+C停止）...")
    # try:
    #     while True:
    #         data = stream.read(4000)
    #         if recognizer.AcceptWaveform(data):
    #             result = recognizer.Result()
    #             print("识别结果:", json.loads(result)["text"])
            
    #             chinese_numbers = chinese_to_arabic(result)
    #             print("Arb识别结果:", chinese_numbers)
  
    # except KeyboardInterrupt:
    #     stream.stop_stream()
    #     stream.close()
    #     p.terminate()
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

import os
import wave
import json
import pandas as pd # کتابخانه جدید برای اکسل
from vosk import Model, KaldiRecognizer

# --- تنظیمات مسیر ---
MODEL_DIR = "vosk-model-fa-0.42"
AUDIO_DIR = "wav_files"
OUTPUT_EXCEL_FILE = "transcription_results.xlsx"
# --------------------

# بررسی وجود پوشه‌ها
if not os.path.isdir(MODEL_DIR):
    print(f"ERROR: Model directory not found: {MODEL_DIR}")
    print("لطفاً مطمئن شوید مدل vosk-model-fa-0.42 در مسیر C:\\speech\\ وجود دارد.")
    exit(1)

if not os.path.isdir(AUDIO_DIR):
    print(f"Warning: Audio directory not found: {AUDIO_DIR}")
    os.makedirs(AUDIO_DIR, exist_ok=True)
    print(f"Folder created: {AUDIO_DIR}. Please place your .wav files inside it.")
    exit(0) 

# بارگذاری مدل
print(f"Loading Model from: {MODEL_DIR}...")
model = Model(MODEL_DIR)
print("Model loaded successfully.")

# لیست برای ذخیره نتایج (آماده‌سازی برای DataFrame)
results_list = []
files_processed = 0

# حلقه برای پردازش تمامی فایل‌های داخل پوشه
for filename in os.listdir(AUDIO_DIR):
    # فقط فایل‌هایی که پسوند WAV دارند را پردازش کن
    if not filename.lower().endswith(".wav"):
        continue
    
    # مسیر کامل فایل صوتی
    filepath = os.path.join(AUDIO_DIR, filename)

    print(f"\nProcessing: {filename}")
    
    try:
        # باز کردن فایل WAV
        wf = wave.open(filepath, "rb")
    except wave.Error as e:
        print(f"Error opening {filename}: {e}. Skipping this file.")
        continue

    # Vosk requires specific audio properties (16000 Hz, mono, 16-bit PCM). 
    # If your files are G.711, they might need conversion if Vosk throws an error.
    if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getcomptype() != "NONE":
        print("Warning: Audio file must be mono, 16-bit PCM. Vosk might fail or produce bad results.")
        # اگر می‌دانید فایل‌های G.711 شما کار می‌کنند، این هشدار را نادیده بگیرید.

    rec = KaldiRecognizer(model, wf.getframerate())
    rec.SetWords(True)

    text = ""
    
    # پردازش صوت
    while True:
        data = wf.readframes(4000)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            res = json.loads(rec.Result())
            text += res.get("text", "") + " "

    # دریافت نتیجه نهایی
    final_res = json.loads(rec.FinalResult())
    text += final_res.get("text", "")

    wf.close()
    
    # اضافه کردن نتیجه به لیست
    results_list.append({
        "نام فایل": filename,
        "متن فایل": text.strip() # حذف فاصله‌های اضافی
    })
    
    print(f"✅ Conversion successful! Data collected for: {filename}")
    files_processed += 1


# --- خروجی اکسل ---
if files_processed == 0:
    print("\n⚠️ No .wav files found in the 'wav_files' directory. Nothing to save.")
else:
    print(f"\nFinalizing results for {files_processed} files...")
    
    # تبدیل لیست نتایج به DataFrame پانداها
    df = pd.DataFrame(results_list)
    
    # ذخیره DataFrame در فایل اکسل
    # index=False برای حذف ستون شماره ردیف پایتون
    try:
        df.to_excel(OUTPUT_EXCEL_FILE, index=False, engine='openpyxl')
        print(f"\n✨ All results successfully saved to Excel file: {OUTPUT_EXCEL_FILE}")
    except Exception as e:
        print(f"\nERROR: Could not save to Excel file. Details: {e}")

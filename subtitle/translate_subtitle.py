import boto3
from botocore.config import Config
from datetime import datetime
import re
from pathlib import Path

boto_config = Config(region_name="ap-southeast-2")
translator = boto3.client("translate", config=boto_config)

index_pattern = r'^\s*\d+\s*$'
timeline_pattern = r'^\s*\d{2}:\d{2}:\d{2}\.\d{3}\s+-->\s+\d{2}:\d{2}:\d{2}\.\d{3}\s*$'

def log(message):
    print(datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f') + " " + str(message))

def translate_text(text, source_lang, target_lang):

    result = None

    try:
        '''
        response 结构如下，

        {
            "TranslatedText": "你好",
            "SourceLanguageCode": "en",
            "TargetLanguageCode": "zh",
            "ResponseMetadata": {
                "RequestId": "bee4afa8-fd7a-492e-84b4-cd823c6d7c27",
                "HTTPStatusCode": 200,
                "HTTPHeaders": {
                "x-amzn-requestid": "bee4afa8-fd7a-492e-84b4-cd823c6d7c27",
                "cache-control": "no-cache",
                "content-type": "application/x-amz-json-1.1",
                "content-length": "79",
                "date": "Thu, 06 Nov 2025 11:18:29 GMT"
                },
                "RetryAttempts": 0
            }
        }
        '''

        response = translator.translate_text(
            Text=text,
            SourceLanguageCode=source_lang,
            TargetLanguageCode=target_lang
        )

        if response['ResponseMetadata']['HTTPStatusCode'] == 200:
            result = response['TranslatedText']

    except Exception as e:
        log(f"Error while translating {text}: {e}")

    return result

def translate_file(source_file_path, target_file_path, source_lang_code, target_lang_code):
    log(f"translate_file({source_file_path})...")

    step_code = 0

    characters_num = 0

    with open(source_file_path, 'r', encoding='utf-8') as source_file, \
        open(target_file_path, 'w', encoding='utf-8') as target_file:
            for line in source_file:
                target_file.write(line)

                if re.match(index_pattern, line):
                    step_code = 1
                elif re.match(timeline_pattern, line):
                    if step_code==1:
                        step_code = 2
                    else:
                        step_code = 0
                else:
                    if step_code==2:
                        line_strip = line.strip()
                        if line_strip:
                            text = translate_text(line_strip, source_lang_code, target_lang_code)
                            characters_num += len(line_strip)
                            if text:
                                target_file.write(f"{text}\n")
                                target_file.flush()
                    else:
                        step_code = 0

    log(f"characters_num: {characters_num}")
    log(f"translate_file({source_file_path})...done.")

    return characters_num

def translate_files(source_file_dir, target_file_dir, source_lang_code, target_lang_code):
    log(f"translate_files(): {source_file_dir}...")

    folder_path = Path(source_file_dir)

    characters_total = 0

    for file in folder_path.glob('*.vtt'):
        source_file_path = file.resolve()

        target_file_name = f"{file.stem}_{target_lang_code}{file.suffix}"
        target_file_path = target_file_dir + target_file_name

        characters_total += translate_file(source_file_path, target_file_path, source_lang_code, target_lang_code)

    log(f"characters_total: {characters_total}")
    log(f"translate_files(): {source_file_dir}...done.")

if __name__=="__main__":
    source_file_dir = "C:/Users/Administrator/home/wiki/subtitle/input/"
    target_file_dir = "C:/Users/Administrator/home/wiki/subtitle/output/"
    
    source_lang_code = "en"
    target_lang_code = "zh"

    translate_files(source_file_dir, target_file_dir, source_lang_code, target_lang_code)

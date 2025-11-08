from docx import Document
import json
from file import *

script_dir = Path(__file__).parent / 'txt'

def get_docx_text(file_path):
    file_path = script_dir / file_path
    doc = Document(file_path)
    text = []
    for paragraph in doc.paragraphs:
        text.append(paragraph.text)
    return text

# Usage

def word_extractor(file_path, state_req = 0):
    file_path = file_path.replace('.docx', '.json')
    end = False

    storage = []
    try:
        with open(script_dir / file_path, 'r') as json_text:
            dict_text = json.load(json_text)
            for item in dict_text:
                if dict_text[item]['type'] == 'C':
                    storage.append(dict_text[item])
                if dict_text[item]['type'] == 'P':
                    storage.append(dict_text[item])
                if dict_text[item]['type'] == 'C+':
                    storage.append(dict_text[item])
                
                #In theory, 'end' only appear at the end of each 角色线, so it's probably ok since there won't be any choices here
                if dict_text[item].get('end') == 'True':
                    end = True

    except FileNotFoundError:
        pass

    content = get_docx_text(file_path.replace('.json', '.docx'))
    list_line_element = []
    dict_line_element = {}
    skip = False  # Initialize skip variable

    j = 0
    for line in content:
        if line and line[-1] == '：':
            skip = True
            line_element = {
            'type': 'D',
            'speaker': line[:-1],
            'info': content[j+1] if j+1 < len(content) else ""  # Handle potential index error
            }
            line_element.update({'state_req': state_req, "r": "True"})
            list_line_element.append(line_element)
        
        elif line and not skip:
            if line != '【转】':
                line_element = {
                    'type': 'D',
                    'info': line
                }  
            else:
                line_element = {
                    'type': 'D',
                    'info': '……'
                }
            line_element.update({'state_req': state_req, 'r': "True"})
            list_line_element.append(line_element)

        elif line and skip:
            skip = False

        j += 1

    i = 0
    for line_element in list_line_element:
        dict_line_element[i] = line_element
        i += 1

    for line_element in storage:
        dict_line_element[i] = line_element
        i += 1   
    if end:
        dict_line_element[i-1].update({
            'end': 'True'
        })

    print(dict_line_element)

    # Fixed: Changed 'dict' to 'dict_line_element'
    json_content = json.dumps(dict_line_element, indent=4, ensure_ascii=False)
    with open(script_dir / file_path, 'w', encoding='utf-8') as file:
        file.write(json_content)

def tree_word_extractor():
    tree_list, unique_tree_list = tree('If_OfIrisesForYesterday_Common_1.json')
    for unique_tree in unique_tree_list:
        word_extractor(unique_tree)

word_extractor('If_OfIrisesForYesterday_Alethes_2.docx', 2)
#tree_word_extractor()
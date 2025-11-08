import json
from functions import *
from pathlib import Path
from time import sleep
script_dir = Path(__file__).parent / 'txt'

def load_file(json_file):
    with open(script_dir / json_file, 'r') as json_file:
        text = json.load(json_file)
    json_file.close()
    return(text)

def load_txt(txt):
    text = []
    with open(script_dir / txt, 'r') as text_file:
        for line in text_file:
            line = line.replace('\n', '')
            text.append(line)
    return(text)

def tree(start = 'test_json_file_1.json'):
    file_list = [start]
    tree_list = []

    while True:
        next_steps = []
        file_not_found = False

        if len(file_list) == 0:
            # Check if file_list is empty at the start of the loop
            unique_tree_list = remove_duplicates(tree_list)
            return(tree_list, unique_tree_list)
            
        file = file_list[-1]

        try:
            text = load_file(file) # returns dictionary of json file
        except FileNotFoundError: 
            # Catch the exception (e.g., FileNotFoundError) if load_file fails
            print(f"File '{file}' does not exist. Skipping this file.")
            file_not_found = True

        tree_list.append(file)
        file_list.remove(file) # Remove file *after* successful load and append
        
        final_key = next(reversed(text))

        try:
            loads = text[final_key]['load']
            for load in loads:
                next_steps.append(load)
        except KeyError:
            next_steps.append('end')
        
        if text[final_key]['type'] == 'C' and not file_not_found:
            next_steps = next_steps[::-1]

            for next_file in next_steps:
                if next_file != 'end':
                    file_list.append(next_file)
                 
        elif not file_not_found:
            if next_steps != 'end':
                file_list.append(next_steps[0])
        
def mass(file_list, mode = 'clear'):
    for file in file_list:

        try:
            text = load_file(file)
        except FileNotFoundError:
            continue

        if mode == 'clear':
            for item in text:
                text[item].update({'r': 'False'})
            text_json = json.dumps(text, indent=4, ensure_ascii=False)
            with open(script_dir / file, 'w') as file_write:
                file_write.write(text_json)
        
        if mode == 'Normal':
            for item in text:
                text[item].update({'state_req': 0})
            text_json = json.dumps(text, indent=4, ensure_ascii=False)
            with open(script_dir / file, 'w') as file_write:
                file_write.write(text_json)

    if mode == 'clear':
        game_state = {'game_state': 'N'}
        with open(script_dir / 'game_state.json', 'w') as game_state_file:
            game_state_file.write(json.dumps(game_state, indent = 4))

        i = 0
        saves_dictionary = {}
        while i < 16:
            saves_dictionary.update({
                str(i): {}
            })
            i += 1
        with open(script_dir / 'save.json', 'w') as save:
            save.write(json.dumps(saves_dictionary, indent = 4))

def reset_saves():
    saves = load_file('save.json')
    for save in saves:
        save_content = saves[save]
        if save_content:
            affection = save_content.get('affection')
            if not affection:
                saves[save].update({
                    'affection': [0, 0, 0]
                })

            game_state = save_content.get('game_state')
            if not game_state:
                saves[save].update({
                    'game_state': 0
                })
    
    text_json = json.dumps(saves, indent = 4, ensure_ascii = False)
    with open(script_dir / 'save.json', 'w') as save_edit:
        save_edit.write(text_json)

def saves_dict():
    saves = load_file('save.json')
    saves_dictionary = {}

    for save in saves:
        try:
            save_progress = saves[save][0]
            save_line = saves[save][1]
            individual_save = {'save_progress': save_progress, 'save_line': save_line}

        except IndexError:
            individual_save = {}

        saves_dictionary.update({
            str(save): individual_save
        })

    text_json = json.dumps(saves_dictionary, indent=4, ensure_ascii=False)
    with open(script_dir / 'save.json', 'w') as save_edit:
        save_edit.write(text_json)

tree_list, unique_tree_list = tree('If_OfIrisesForYesterday_Common_1.json')
#mass(unique_tree_list, 'Normal')
import json
from functions import *
from file import *
from time import sleep

from pathlib import Path

script_dir = Path(__file__).parent / 'txt'

def check_line(text, item, affection = [0,0,0]):
    answer_expectation = 0
    print_data = ''

    #line types:
    #D dialogue
    #C choice
    #P Portal (load next scene)
    #C+ 好感check

    portal = False

    if text[item]['type'] == 'D' or text[item]['type'] == 'C+':
        #Both dialogue and 好感check have possible speakers
        if text[item].get('speaker') != None:
            print_data = text[item]['speaker'] + '\n「' + text[item]['info'] + '」'

        else:
            print_data = '「' + text[item]['info'] + '」'

    elif text[item]['type'] == 'C':
        #Don't forget to check for game state!
        #0 normal, 1 chei, 2 alethes

        for choice in text[item]['info']:
            print_data += str(answer_expectation + 1) + ' ' + choice + '\n'
            answer_expectation += 1
        print_data = print_data.rstrip('\n')

    elif text[item]['type'] == 'P':
        print_data = ''
        portal = True
    
    read = text[item].get('r')
    if read == None or read == 'False':
        read = False
    else:
        read = True

    loads = text[item].get('load')
    end = text[item].get('end')
    state_req = text[item].get('state_req')
    affection_req = text[item].get('affection_req')

    return(print_data, answer_expectation, loads, end, read, portal, state_req, affection_req)

def check_line_saves(text, item):
    print_data = ''
    if text[item]['type'] == 'D':
        if text[item].get('speaker') != None:
            print_data = text[item]['speaker'] + ' 「' + text[item]['info'] + '」'

        else:
            print_data = '「' + text[item]['info'] + '」'

    elif text[item]['type'] == 'C':
        answer_expectation = 0
        print_data += '选择支 「'
        for choice in text[item]['info']:
            print_data += str(answer_expectation + 1) + ' ' + choice + '; '
            answer_expectation += 1
        print_data = print_data.rstrip('; ')
        print_data += '」'

    return(print_data)

def update_read(text, file_path):
    text_json = json.dumps(text, indent=4, ensure_ascii=False)
    with open(script_dir / file_path, 'w') as file:
        file.write(text_json)

def save_progress(file, line, affection, game_state, slot):
    with open(script_dir / 'save.json', 'r') as save_file:
        save = json.load(save_file)
    
    save_dictionary = {
        'save_progress': file,
        'save_line': line,
        'affection': affection,
        'game_state': game_state
        }

    save.update({str(slot): save_dictionary})
    save_json = json.dumps(save, indent=4)

    with open(script_dir / 'save.json', "w") as save_file:
        save_file.write(save_json)

def text_reader(file, line, affection = [0, 0, 0], game_state = '0'):
    while True: 
        try:
            text = load_file(file)

            #放到这里来是为了防止在体验版里无限叠加好感（尴尬
            affection_changes = affection_changes_plural[answer_int - 1]
            affection = [a + b for a, b in zip(affection, affection_changes)] #affection change in 1 line; it works
            affection_changes = [0, 0, 0]
            affection_changes_plural = None
        except FileNotFoundError:
            print('当前为体验版剧情，由于作者只写了Alethes线，其他线路的剧情文件暂未完成，敬请期待完整版发布！')
            file = file_cache
            text = load_file(file)
        except UnboundLocalError:
            pass
        except TypeError:
            pass
        #except:
            #print('gal_test > text_reader > affection update')
            #pass

        #print(affection)
        game_progress = file.rsplit('_')
        game_progress = game_progress[2] + ' ' + game_progress[3]
        print(game_progress.replace('.json', ''))

        load_break = False

        file_cache = file

        quick = False
        #quick = True

        for item in text:
            double_break = False
            while True and int(item) > int(line) - 1:
                line = 0
                print_data, answer_expectation, load, end, r, portal, state_req, affection_req = check_line(text, item)
                if state_req <= game_state:
                    text[item].update({'r': 'True'})

                    #print(print_data + str(state_req) + ' ' + str(game_state) + ' ' + str(affection_req))
                    print(print_data)
                    choice = False

                    if answer_expectation > 0:
                        #is choice
                        choice = True
                        affection_changes_plural = text[item].get('affection')

                    if (quick == False) or (r == False or choice):
                        answer = lowput('>>> ')
                    else: 
                        sleep(0.025)
                        answer = None
        
                    if answer == 's':
                        load_save(1, file, item, affection, game_state)
                        print('Progress saved!')
                        update_read(text, file)
                        if choice != True and end == None:
                            break
                            
                    if answer == 'q' or end != None:
                        double_break = True
                        update_read(text, file)
                        print('Progress halted')
                        break

                    if answer == 'f':
                        quick = True

                    if portal == True:
                        update_read(text, file)
                        #print(load[0])
                        file = load[0]
                        break
                    
                    if affection_req:
                        if all(a >= b for a, b in zip(affection, affection_req)):
                            file = load[0]
                            load_break = True
                            break

                    if choice == True:
                        update_read(text, file)
                        try:
                            answer_int = int(answer)
                            if answer_int <= answer_expectation and answer_int > 0:
                                file = load[answer_int - 1]
                                load_break = True
                                break

                        except ValueError:
                            pass
                        except:
                            print('gal_test > text_reader > choice')
                    else:
                        break
                else:
                    break

            if double_break == True:
                break

            if load_break == True:
                #so that I can immediatly break out of loops when loading higher state files
                break
        if double_break == True:
            #结束进程
            break
    return

def load_progress(save_number):
    save_number = str(save_number)
    with open(script_dir / 'save.json', 'r') as save_file:
        saves = json.load(save_file)
    save = saves[save_number]

    file = save.get('save_progress')
    line = save.get('save_line')
    affection = save.get('affection')
    game_state = int(save.get('game_state'))

    text_reader(file, line, affection, game_state)

def load_save(state, savefile, item, input_affection = [0,0,0], input_game_state = 0): 
    #save ui

    with open(script_dir / 'save.json', 'r') as save_file:
        saves = json.load(save_file)
    
    save_list = []

    for save in saves:
        save_content = saves[save]
        if save_content:
            file = save_content.get('save_progress')
            line = save_content.get('save_line')
            affection = save_content.get('affection')
            game_state = save_content.get('game_state')
            text = load_file(file)

            game_progress = file.rsplit('_')
            game_progress = game_progress[2] + ' ' + game_progress[3]
            game_progress = game_progress.replace('.json', '')

            print_output = check_line_saves(text, line)
            print(str(int(save) + 1)+ ' ' + game_progress + ': ' + print_output + str(affection) + str(game_state))
            save_list.append([file, line])

        else:
            print(str(int(save) + 1) + ' Empty save file')
            save_list.append(None)
    
    while True:
        answer = lowput('>>> ')
        
        try:
            answer = int(answer) - 1
            if state == 0:
                if answer >= 0:
                    save_element = save_list[answer]
                    if save_element != None:
                        load_progress(answer)
                        break
                    else:
                        print('Empty save file!')
            elif state == 1:
                if answer >= 0 and answer < 16:   
                    save_progress(savefile, item, input_affection, input_game_state ,answer)
                    break

        except ValueError:
            pass
        except IndexError:
            pass
        #except:
        #    print('gal_construct > load_save')
        #    continue

def new_game(file = 'test_json_file_1.json'):
    text_reader(file, 0, game_state=2)

def get_game_state():
    try:
        with open(script_dir / 'game_state.json', 'r') as game_state_file:
            game_state_dictionary = json.load(game_state_file)
        
        game_state = game_state_dictionary.get('game_state')
        return(game_state)
    
    except FileNotFoundError:
        game_state = {'game_state': 2, #体验版only
                      #'game_state': 0, #完整版起始
                      'Iris': 0,
                      'Eruthra': 0,
                      'Chei': 0
                      }
        with open(script_dir / 'game_state.json', 'x') as game_state_file:
            game_state_file.write(json.dumps(game_state, indent = 4))
        return(game_state.get('game_state'))

    except json.JSONDecodeError:
        game_state = {'game_state': 2, #体验版only
                      #'game_state': 0, #完整版起始
                      'Iris': 0,
                      'Eruthra': 0,
                      'Chei': 0
                      }
        with open(script_dir / 'game_state.json', 'w') as game_state_file:
            game_state_file.write(json.dumps(game_state, indent = 4))
        return(game_state.get('game_state'))
    except:
        print('gal_test > get_game_state')
        return(0)


#load_progress(0)
#text_reader("test_json_file_1.json", 0)

#text_reader("If_OfIrisesForYesterday_CHEI_7.json", 0, affection=[3,1,3], game_state=2)

#load_save(0, None, None)
from gal_construct import *
from pathlib import Path

from gal_construct import *

def clear_game_data():
    tree_list, unique_tree_list = tree()
    mass(unique_tree_list)
    tree_list, unique_tree_list = tree('If_OfIrisesForYesterday_Common_1.json')
    mass(unique_tree_list)
    Path('game_state.json').unlink(missing_ok=True)
    get_game_state()
    print('Game data cleared!')

controls = {
    1: new_game,
    2: load_save,
    3: print,
    4: clear_game_data,
    5: new_game,
    6: 'break'
}

controls_input = {
    1: (),
    2: (0, None, None),
    3: ('In game, enter "s" to save, "q" to quit and "f" to fast forward'),
    4: (),
    5: ('If_OfIrisesForYesterday_Common_1.json'),
    6: None
}

def main(answer0):
    print(get_game_state())
    answer = None
    while True:
        print('1 New game \n2 Load save \n3 Controls \n4 Clear game data \n5 If_OfIrisesForYesterday_Test \n6 Quit')
        if answer0 == 0:
            answer = lowput('>>> ')
        try:
            idx = int(answer)
            func = controls.get(idx)
            
            try:
                if controls[idx] == 'break':
                    break
            except:
                pass

            args = controls_input.get(idx, ())
            # ensure args is a sequence to unpack; wrap non-sequence values
            if not isinstance(args, (tuple, list)):
                args = (args,)
            if func:
                func(*args)
        except:
            pass

main(0)
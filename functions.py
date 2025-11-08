def remove_duplicates(lst):
    return list(dict.fromkeys(lst))

def lowput(prompt):
    answer = input(prompt)
    answer = str(answer).lower()
    return(answer)


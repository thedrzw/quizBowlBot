import time
t1 = time.time()
import pandas as pd

data = {
'catagory': [],
'question': [],
'full_ans': [],
'ans1': [],
'ans2': [],
'ans3': [],
'ans4': [],
'ans5': [],
'ans6': [],
'ans7': [],
'ans8': [],
'ans9': [],
'ans10': [],
'ans11': [],
'ans12': [],
'ans13': [],
'ans14': [],
'ans15': [],
}

def add_data(catagory, question, full_ans, answers):
    if len(answers) > 15:
        print('that is too many diddly darn answers my man')
        return
    
    data['catagory'].append(catagory)
    data['question'].append(question)
    data['full_ans'].append(full_ans)

    for x in range(15):
        input_num = x + 1
        input_name = 'ans' + str(input_num)
        
        if len(answers) > x:
            data[input_name].append(answers[x])
        else:
            data[input_name].append('')


#-----------------------------------------


import docx

def is_question(text): #change
    for x in range(1, 22):
        indicator = str(x) + '.'
        if indicator in text:
            return True
    return False

def is_answer(text): #change
    if 'ANSWER' in text:
        return True
    else:
        return False

def is_catagory(text): #change
    if '<' in text:
        return True
    else:
        return False


def is_bold(document):
    txt_list = []
    bold_list = []
    for para in document.paragraphs:
        for run in para.runs:
            txt_list.append(run.text)
            if run.bold:
                bold_list.append(True)
            else:
                bold_list.append(False)
    return [txt_list, bold_list]


document = docx.Document(r'question_extract\packets\2022 NASAT Round 10.docx') #change
lists = is_bold(document)
text = lists[0] #text is a big list containing all the text in the document seperated into chunks
bold = lists[1] #bold is a big list contianing only True or False that corresponds to 'text' var


for t in range(len(text)):
    if 'Bonuses' in text[t]:
        text = text[:t]
        break
print(text)


loop = 0
question_index = []
answer_index = []
catagory_index = []
looking_for = 'question'
for section in text:
    if looking_for == 'question' and is_question(section):
        question_index.append(loop)
        looking_for = 'answer'

    if looking_for == 'answer' and is_answer(section):
        answer_index.append(loop)
        looking_for = 'catagory'

    if looking_for == 'catagory' and is_catagory(section):
        catagory_index.append(loop)
        looking_for = 'question'

    loop = loop + 1


loop = 0
question_txt = []
answer_txt = []
catagory_txt = []
bold_answers = []
while True:
    bold_answer = []

    current_question = question_index[loop]
    current_answer = answer_index[loop]
    current_catagory = catagory_index[loop]
    try:
        next_question = question_index[loop + 1]
    except IndexError:
        next_question = len(text) - 1

    question = ''
    answer = ''
    catagory = ''

    for inbetween in range(current_question, current_answer):
        question = question + text[inbetween] 

    for inbetween in range(current_answer, current_catagory):
        answer = answer + text[inbetween]

        if bold[inbetween] == True:
            bold_answer.append(text[inbetween])
    bold_answers.append(bold_answer)    

    for inbetween in range(current_catagory, next_question):
        catagory = catagory + text[inbetween]

    question_txt.append(question)
    answer_txt.append(answer)
    catagory_txt.append(catagory)

    loop = loop + 1

    if loop == len(question_index):
        break


for q in range(len(question_txt)):
    question_txt[q] = ''.join(question_txt[q].splitlines()) #get rid of line breaks

    question_txt[q] = question_txt[q][3:] #get rid of question numbers
    if question_txt[q][0:1] == ' ':
        question_txt[q] = question_txt[q][1:]

for a in range(len(answer_txt)):
    answer_txt[a] = ''.join(answer_txt[a].splitlines()) #get rid of line breaks

    answer_txt[a] = answer_txt[a][8:] #get rid of "ANSWER: " text

for b in range(len(bold_answers)):
    for ans in range(len(bold_answers[b])):
        bold_answers[b][ans] = ''.join(bold_answers[b][ans].splitlines())
        bold_answers[b][ans] = bold_answers[b][ans].lower()

for b in range(len(bold_answers)):
    while '' in bold_answers[b]:
        bold_answers[b].remove('')

    bold_answers[b] = [*set(bold_answers[b])]

subjects = ['science', 'history', 'literature', 'mythology', 'religion', 'geography', 'philosophy', 'art', 'current event', 'trash']
for s in range(len(catagory_txt)):
    subject_found = False
    for subject in subjects:
        if subject in catagory_txt[s].lower():
            catagory_txt[s] = subject
            subject_found = True
            break

    if subject_found == False:
        catagory_txt[s] = 'other'


for set in range(len(question_txt)):
    add_data(catagory_txt[set], question_txt[set], answer_txt[set], bold_answers[set])

    print(catagory_txt[set])
    print(question_txt[set])
    print(answer_txt[set])
    print(bold_answers[set])
    print('---------------------------')


df = pd.DataFrame(data)
df.to_csv(r'bot\questions\general_questions.csv', mode='a', index=False, header=False)


t2 = time.time()
print(f'Done! Took {t2-t1} seconds.')
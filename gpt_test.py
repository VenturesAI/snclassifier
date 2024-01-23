#Place code here: snclassifier_djangoapp/predictions/get_youtube_predictions.py in method get_youtube_predictions() 
#get as input pandas dataframe with column 'Comment' from from .parser.parser import get_video_comments. 
# return pandas dataframe with two columns: "Comment", "Predictions"
from decouple import config
from openai import OpenAI
import pandas as pd
import json

# data for test to use it as input
comments = ["труд всегда приносил пользу! правильный подход!","ходунки какая цена?", "можно подумать москвичи знают хорошо этого фургало....", "еще как.каждый день свеженькую.", "классно придумано красота", "господи, как они надоели. всю ерунду выставляют. мы что рыбу не кушаем повашему? пусть себе кушает на здоровье раз купил. наверное разбогател чуть чуть.", "жамь что мама ефремова нисделала вовремя оборт.", "кто этот бред пишет", "пиши сразу путину раз такая смелая", "как же здорово осознавать то, что людей поддерживают, помогают, стимулируют!", "какие жалкие", "с него первого и надо начинать! на пенсию его на минимальную", "ефремов подлец", "а ты не помнишь как русских гнали из всех союзных республик, а сколько вырезали в чечне, не в курсе или тебе кавказцы нравятся горячие парни, так поверь русские есть гораздо погорячее", "быbает хочешь послать человека а глянешь на него и понимаешь уже он везде был", "да чего уж между вертолетами,настя.а между небоскрёбами раскорячиться слабо?", "плохая версия! обнищание крестьянских масс, это конечно не социальная проблема!", "что то ни какого азарта в игре,напоминает плей офф игры с сибирью", "сначала благополучно все разрушили,а теперь взялись строить. ещё бы зарплаты медикам повысили", "как это развидеть!", "давно пора и едросов тоже","какая жесть", "очень круто,хорошо что есть такие люди,которые пишут такие прекрасные вещи", "она, когда идёт не боится сломаться пополом?", "не о том думаете", "она просто пытается заинтересовать людей, чтобы потом на них заработать. неужели есть ещё такие наивные, которые это не видят?", "раньше врачи действительно лечили ,боролись за каждого больного ,а сейчас оказывают помощь ! во время пандемии люди умирали от рака , инфарктов ,почему их не лечили ?"]  # Предположим, что здесь список ваших комментариев
df = pd.DataFrame({"Comment": comments})

#Создаём метод, который копируем потом в snclassifier_djangoapp/predictions/get_youtube_predictions.py

def get_youtube_predictions(comments_df):
    API_KEY = config('API_GPT_KEY')
    
    # Create a list from the values in the "Comments" column
    comments = comments_df['Comment'].tolist()
    # Calculate the sum of words for all elements in the list
    total_word_count = sum(len(text.split()) for text in comments)
    #for test
    #print(total_word_count)

    comments_str = ""
    for element in comments:
        comments_str =  comments_str + "-\"" + str(element).replace("\"","") + "\" \n"
    client = OpenAI(api_key = API_KEY)

    #for test
    #print(comments_str)

    completion = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[
            #classify comment as Negative, Neutral, Positive
        {"role": "system", "content": "Определи настроение каждого комментария из предоставленного списка. Настроение может быть: Негативное, Нейтральное, Позитивное. Каждый комментарий и его настроение положи через запятую в фигурные скобки, как здесь: {\"комментарий\", \"настроение\"}"},
        {"role": "user", "content": comments_str}
    ]
    )

    sentiment = completion.choices[0].message.content.lower()
    result = sentiment.split("\n")
    #for test
    #print(result)

    # Extract pairs from JSON-like strings and create a list of dictionaries
    data = [json.loads(s.replace('{', '[').replace('}', ']')) for s in result]

    # Create a DataFrame
    df = pd.DataFrame(data, columns=['Comment', 'Predictions'])

    # Create a mapping dictionary for replacement
    replace_dict = {'негативное': 0, 'нейтральное': 1, 'позитивное': 2}

    # Replace values in 'Predictions' column
    df['Predictions'] = df['Predictions'].replace(replace_dict)
    df.to_csv('your_filename.csv', index=False)
    # Filter out rows with values other than '0', '1', and '2'
    valid_values = [0, 1, 2]  # Adjust if necessary
    df = df[df['Predictions'].isin(valid_values)]


    #for test
    #print(df.head(5))
    
    # Return the DataFrame
    return df

#Test the method
res_df = get_youtube_predictions(df)
print(res_df.head(10))
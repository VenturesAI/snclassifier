#Here you will find method get_youtube_predictions(comments) which requires as imput pandas DataFrame with column "Comment".
#As output you will get tensor with predictions, where 0 - negative comment, 1 - neutral, 2 -positive.

from decouple import config
from openai import OpenAI
import pandas as pd
import json
    
def get_youtube_predictions(comments_df):
    API_KEY = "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"
    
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

